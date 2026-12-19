import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import subprocess

root = Path('/workspace/scratch/p2343/source')
out = Path(__file__).resolve().parent
compilers = {
    'base': Path('/workspace/scratch/p2344/build-first/newlangc'),
    'first': Path('/workspace/scratch/p2343/build/newlangc'),
}
inputs = {}
for family, paths in {
    'p1217': 'tests/p1217/sources/*no-write*.nl',
    'p1188': 'tests/p1188/c254/sources/9*.nl',
    **{family: f'tests/{family}/N-*.nl' for family in (
        'p1347', 'p1351', 'p1355', 'p1359')},
}.items():
    for path in sorted(root.glob(paths)):
        inputs[family, path.stem] = path.read_bytes()
for family in ('p2109', 'p2112'):
    for name, source, case in runpy.run_path(str(root / 'tests' / family / 'cases.py'))['cases']():
        if case.get('after', case.get('c17')):
            inputs[family, name] = source.encode()


def call(bin_path, args, destination):
    result = subprocess.run([bin_path, *args], capture_output=True, timeout=16)
    destination.with_suffix('.stdout').write_bytes(result.stdout)
    destination.with_suffix('.stderr').write_bytes(result.stderr)
    return {
        'rc': result.returncode,
        'codes': re.findall(r'\[([^\]\n]+)\]', result.stderr.decode()),
        'stdout_bytes': len(result.stdout),
    }


def snapshot(path):
    stat = path.stat()
    return path.read_bytes(), stat.st_ino, stat.st_mtime_ns, stat.st_ctime_ns


rows = []
for (family, name), payload in inputs.items():
    folder = out / family / name
    folder.mkdir(parents=True, exist_ok=True)
    source = folder / 'original.nl'
    source.write_bytes(payload)
    row = {'family': family, 'case': name, 'bytes': len(payload),
           'sha256': hashlib.sha256(payload).hexdigest()}
    for variant, binary in compilers.items():
        runs = folder / variant
        runs.mkdir(exist_ok=True)
        row[variant] = {
            'check': call(binary, ['--check', source], runs / 'check'),
            'c17': call(binary, [source], runs / 'emit'),
        }
        named = runs / 'named.c'
        missing = runs / 'absent.c'
        missing.unlink(missing_ok=True)
        named.write_bytes(b'Sentinel: original C17\n')
        before = snapshot(named)
        entry = row[variant]
        entry['named'] = call(binary, ['--emit-c17-to', named, source], runs / 'named')
        entry['absent'] = call(binary, ['--emit-c17-to', missing, source], runs / 'absent')
        assert entry['c17']['rc'] == entry['named']['rc'] == entry['absent']['rc']
        assert entry['named']['stdout_bytes'] == entry['absent']['stdout_bytes'] == 0
        assert not list(runs.glob('*.tmp.*'))
        if entry['c17']['rc'] != 0:
            assert entry['c17']['stdout_bytes'] == 0 and before == snapshot(named) and not missing.exists()
            entry['preserved'] = True
        else:
            assert named.read_bytes() == missing.read_bytes() == (runs / 'emit.stdout').read_bytes()
            entry['c17_sha256'] = hashlib.sha256(named.read_bytes()).hexdigest()
    rows.append(row)
    parts = []
    for variant in compilers:
        parts.append(', '.join(f"{key} {row[variant][key]['rc']} {row[variant][key]['codes']}"
                               for key in ('check', 'c17')))
    print(f'{family} {name}: {" -> ".join(parts)}', flush=True)
(out / 'comparison.json').write_text(json.dumps(rows, indent=2) + '\n')
