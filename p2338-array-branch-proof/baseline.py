import hashlib
import json
from pathlib import Path
import resource
import subprocess
import sys

resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
root = Path(__file__).resolve().parent
compiler = Path(sys.argv[1])
phase = sys.argv[2]
names = sys.argv[3:]
prior = b'/* prior output */\n'
for name in names:
    source = root / 'first' / name
    data = source.read_bytes()
    output = root / 'raw' / phase / source.stem
    output.mkdir(parents=True, exist_ok=False)
    old = output / 'prior.c'
    absent = output / 'absent.c'
    old.write_bytes(prior)
    before = old.stat()
    results = {}
    for label, args in {
        'check': ['--check', str(source)],
        'c17': [str(source)],
        'named-prior': ['--emit-c17-to', str(old), str(source)],
        'named-absent': ['--emit-c17-to', str(absent), str(source)],
    }.items():
        result = subprocess.run([str(compiler), *args], capture_output=True, timeout=30)
        (output / (label+'.stdout')).write_bytes(result.stdout)
        (output / (label+'.stderr')).write_bytes(result.stderr)
        results[label] = {'rc': result.returncode,
                          'diagnostic': result.stderr.decode(errors='replace').splitlines()[:1],
                          'stdout_bytes': len(result.stdout)}
    after = old.stat()
    summary = {'name': name, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest(),
               'results': results, 'prior_preserved': old.read_bytes() == prior and
               (before.st_ino, before.st_mtime_ns) == (after.st_ino, after.st_mtime_ns),
               'absent_exists': absent.exists()}
    (output / 'summary.json').write_text(json.dumps(summary, indent=2)+'\n')
    print(json.dumps(summary), flush=True)
