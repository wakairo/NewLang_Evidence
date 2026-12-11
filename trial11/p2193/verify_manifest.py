"""Verify every restored evidence member against the frozen manifest."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
manifest = json.loads((root / 'manifest.json').read_text())
restored = []
for path in sorted(root.rglob('*')):
    if path.is_symlink():
        raise ValueError(f'unexpected symlink {path}')
    if path.is_dir() or path == root / 'manifest.json':
        continue
    contents = path.read_bytes()
    restored.append(dict(path=path.relative_to(root).as_posix(),
                         bytes=len(contents),
                         sha256=hashlib.sha256(contents).hexdigest()))
assert restored == manifest['members']
assert len(restored) == manifest['count']
assert sum(member['bytes'] for member in restored) == manifest['bytes']
print(f"Verified {manifest['count']} evidence files, {manifest['bytes']} bytes")
