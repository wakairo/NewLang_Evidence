from hashlib import sha256
import json
from pathlib import Path
import subprocess

home = Path(__file__).resolve().parent
old = home.parent / 'repair-7861832373' / 'build' / 'newlangc_p534'
new = home / 'build' / 'newlangc_p534'
source_root = home / 'source' / 'tests'
raw = home / 'raw' / 'frozen-opt-in'
raw.mkdir(parents=True, exist_ok=True)
results = {}
for suite in ('p534', 'p541'):
    fixtures = json.loads((source_root / suite / 'frozen.json').read_text())['cases']
    for name, case in fixtures.items():
        source = source_root / suite / (name + '.nl')
        assert sha256(source.read_bytes()).hexdigest() == case['sha256']
        for mode, flags in (('check', ('--check',)), ('c17', ())):
            label = f'{suite}-{name}-{mode}'
            observations = []
            for origin, compiler in (('old', old), ('new', new)):
                call = subprocess.run([str(compiler), *flags, str(source)],
                                      capture_output=True, timeout=30)
                (raw / (label+'-'+origin+'.stdout')).write_bytes(call.stdout)
                (raw / (label+'-'+origin+'.stderr')).write_bytes(call.stderr)
                observations.append((call.returncode, call.stdout, call.stderr))
            assert observations[0] == observations[1], label
            results[label] = observations[1][0]
(raw / 'summary.json').write_text(json.dumps(results, sort_keys=True, indent=2)+'\n')
print('frozen opt-in exact old/new:',len(results),'same',flush=True)
