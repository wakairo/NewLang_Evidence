from pathlib import Path
import json
import os
import subprocess
import sys
import time

root = Path(__file__).resolve().parent
qualified = root / 'qualified'
mode, *names = sys.argv[1:]
selected = set(names)
assert mode in {'base', 'candidate'} and selected
inventory = json.loads((qualified / 'release-inventory.json').read_text())
found = set()
for case in inventory['tests']:
    name = case['name']
    if name not in selected:
        continue
    found.add(name)
    props = {item['name']: item['value'] for item in case['properties']}
    folder = qualified / f'release-replay-{mode}' / name
    folder.mkdir(parents=True)
    tmp = folder / 'tmp'
    tmp.mkdir()
    env = dict(os.environ, TMPDIR=str(tmp))
    env.update(item.split('=', 1) for item in props.get('ENVIRONMENT', []))
    command = [arg.replace(str(root / 'qualify-release/newlangc'),
                           str(root / 'baseline/newlangc')) if mode == 'base' else arg
               for arg in case['command']]
    start = time.monotonic()
    status = 124
    stdout = folder / 'stdout'
    stderr = folder / 'stderr'
    with stdout.open('wb') as out, stderr.open('wb') as err:
        try:
            status = subprocess.run(command, cwd=props['WORKING_DIRECTORY'], env=env,
                                    stdout=out, stderr=err, timeout=360).returncode
        except subprocess.TimeoutExpired:
            pass
    receipt = dict(name=name, mode=mode, command=command,
                   initial_timeout_s=props['TIMEOUT'], timeout_s=360,
                   wall_s=round(time.monotonic() - start, 3), exit=status)
    (folder / 'result.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt), flush=True)
    assert status == 0
assert found == selected
