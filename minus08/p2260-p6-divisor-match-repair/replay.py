from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys


compiler, inputs, output = map(lambda s: Path(s).resolve(), sys.argv[1:])
output.mkdir()
result = []
for source in sorted(inputs.glob('*.pank')):
    folder = output / source.stem
    folder.mkdir()
    named, fresh = folder / 'named.c', folder / 'fresh.c'
    sentinel = b'previous complete output\0\xff\n'
    named.write_bytes(sentinel)
    old = named.stat()
    observations = {}
    for name, options in (('check', ['--check']), ('stdout', []),
                          ('named', ['--emit-c17-to', str(named)]),
                          ('fresh', ['--emit-c17-to', str(fresh)])):
        argv = [str(compiler), *options, str(source)]
        p = subprocess.run(argv, capture_output=True, timeout=45)
        (folder / (name + '.stdout')).write_bytes(p.stdout)
        (folder / (name + '.stderr')).write_bytes(p.stderr)
        observations[name] = dict(argv=argv, status=p.returncode, bytes=len(p.stdout),
                                  diagnostic=p.stderr.decode(errors='replace').strip())
    now = named.stat()
    statuses = [o['status'] for o in observations.values()]
    if statuses == [0, 0, 0, 0]:
        assert (folder / 'stdout.stdout').read_bytes() == named.read_bytes() == fresh.read_bytes()
    else:
        assert all(o['bytes'] == 0 for o in observations.values()) and not fresh.exists()
        assert named.read_bytes() == sentinel
        assert (old.st_ino, old.st_mtime_ns, old.st_ctime_ns) == (now.st_ino, now.st_mtime_ns, now.st_ctime_ns)
    raw = source.read_bytes()
    result.append(dict(source=source.name, bytes=len(raw), sha256=sha256(raw).hexdigest(),
                       observations=observations))
    print(source.stem, statuses, sha256(raw).hexdigest(), observations['check']['diagnostic'])
(output / 'results.json').write_text(json.dumps(result, indent=2) + '\n')
