from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys


compiler = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2]).resolve()
out.mkdir()
expected = dict((name, digest) for digest, name in
                (row.split() for row in Path('first/SHA256SUMS').read_text().splitlines()))
for name, digest in expected.items():
    assert sha256((Path('first') / name).read_bytes()).hexdigest() == digest, name

results = []
for source in sorted(Path('first').glob('*.pank')):
    folder = out / source.stem
    folder.mkdir()
    old, absent = folder / 'existing.c', folder / 'absent.c'
    preserved = b'/* previous complete output */\n\x00\xff'
    old.write_bytes(preserved)
    start = old.stat()
    reports = {}
    for label, flags in (('check', ['--check']), ('stdout', []),
                         ('named', ['--emit-c17-to', old]),
                         ('absent', ['--emit-c17-to', absent])):
        argv = list(map(str, (compiler, *flags, source)))
        p = subprocess.run(argv, capture_output=True, timeout=60)
        (folder / f'{label}.stdout').write_bytes(p.stdout)
        (folder / f'{label}.stderr').write_bytes(p.stderr)
        reports[label] = dict(argv=argv, status=p.returncode,
                              c_bytes=len(p.stdout),
                              diagnostic=p.stderr.decode(errors='replace').strip())
    finish = old.stat()
    no_clobber = ((start.st_dev, start.st_ino, start.st_mtime_ns, start.st_ctime_ns) ==
                  (finish.st_dev, finish.st_ino, finish.st_mtime_ns, finish.st_ctime_ns) and
                  old.read_bytes() == preserved and not absent.exists() and
                  not list(folder.glob('*.tmp.*')))
    results.append(dict(source=source.name, bytes=source.stat().st_size,
                        sha256=expected[source.name], reports=reports,
                        no_clobber=no_clobber))
    print(source.name, [report['status'] for report in reports.values()],
          reports['check']['diagnostic'].splitlines()[0], no_clobber)
(out / 'results.json').write_text(json.dumps(results, indent=2) + '\n')
assert len(results) == 7
assert all(row['no_clobber'] and all(report['status'] == 3 and report['c_bytes'] == 0 and
           re.search(r'error\([^)]*\)\[[^]]*\]', report['diagnostic'])
           for report in row['reports'].values()) for row in results)
