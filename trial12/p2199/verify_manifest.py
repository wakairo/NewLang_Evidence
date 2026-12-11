"""Verify the restored cohort's complete member set, byte sizes and hashes."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
manifest_path = root / 'manifest.json'
manifest = json.loads(manifest_path.read_text())
members = []
for path in sorted(root.rglob('*')):
    if path.is_symlink():
        raise ValueError(f'Unexpected symlink {path}')
    if path == manifest_path or path.is_dir():
        continue
    if not path.is_file():
        raise ValueError(f'Unexpected member type {path}')
    data = path.read_bytes()
    members.append({'path': path.relative_to(root).as_posix(), 'bytes': len(data),
                    'sha256': hashlib.sha256(data).hexdigest()})
assert members == manifest['members']
assert len(members) == manifest['count']
assert sum(member['bytes'] for member in members) == manifest['bytes']
print(f"Verified {manifest['count']} files / {manifest['bytes']} bytes")
