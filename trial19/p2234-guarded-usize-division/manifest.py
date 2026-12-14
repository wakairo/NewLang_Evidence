from hashlib import sha256
from pathlib import Path
import json
import sys

mode, arg = sys.argv[1:]
root = Path(arg)
manifest = root / 'manifest.json'
members = []
for path in sorted(root.rglob('*')):
    assert not path.is_symlink()
    if path.is_file() and path != manifest:
        raw = path.read_bytes()
        members.append(dict(path=path.relative_to(root).as_posix(),
                            bytes=len(raw), sha256=sha256(raw).hexdigest()))
qualification = json.loads((root/'qualified/qualification.json').read_text())
report = dict(owner='P6', issue=2234, trial=19,
              head=qualification['head'], tree=qualification['tree'],
              parents=qualification['parents'], base=qualification['base'],
              members=members, files=len(members), bytes=sum(m['bytes'] for m in members))
if mode == 'write':
    assert not manifest.exists()
    manifest.write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
else:
    assert mode == 'verify' and json.loads(manifest.read_text()) == report
print('members', report['files'], 'bytes', report['bytes'],
      'manifest_sha256', sha256(manifest.read_bytes()).hexdigest())
