from hashlib import sha256
from pathlib import Path
import json
import shutil
import sys

mode = sys.argv[1]
root = Path(sys.argv[2])
manifest = root / 'manifest.json'
if mode == 'copy':
    for directory in ('first', 'evidence', 'baseline', 'candidate'):
        for source in Path(directory).rglob('*'):
            relative = source.relative_to(directory)
            if any(p in ('build','tmp','__pycache__') for p in relative.parts) or not source.is_file():
                continue
            raw = source.read_bytes()
            if raw.startswith(b'\x7fELF') or source.is_symlink():
                continue
            dest = root / directory / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(raw)
    for name in ('archive-qualification.py', 'final-targets.py', 'replay-originals.py',
                 'qualification-summary.py', 'sanitizer-focus.sh'):
        shutil.copyfile(name, root/name)
    mode = 'write'
identity = (root/'evidence/public-identity.txt').read_text().split()
members = []
for path in sorted(root.rglob('*')):
    assert not path.is_symlink()
    if path.is_file() and path != manifest:
        data = path.read_bytes()
        members.append({'path': path.relative_to(root).as_posix(), 'bytes': len(data),
                        'sha256': sha256(data).hexdigest()})
report = dict(issue=2260, owner='P6', head=identity[0], tree=identity[1], parents=identity[2:],
              files=len(members), bytes=sum(m['bytes'] for m in members), members=members)
if mode == 'write':
    assert not manifest.exists()
    manifest.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
else:
    assert mode == 'verify' and json.loads(manifest.read_text()) == report
print('files', report['files'], 'bytes', report['bytes'], 'manifest_sha256',
      sha256(manifest.read_bytes()).hexdigest())
