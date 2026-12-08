"""Record evidence bytes and compare them with a fresh HTTPS restore."""

import hashlib
import json
import sys
from pathlib import Path


root = Path(sys.argv[1])
manifest = root / "manifest.json"
files = {}
for path in sorted(root.rglob("*")):
    assert not path.is_symlink(), path
    if path == manifest or path.is_dir():
        continue
    assert path.is_file(), path
    data = path.read_bytes()
    assert len(data) < 100 * 1024**2, path
    files[path.relative_to(root).as_posix()] = [len(data), hashlib.sha256(data).hexdigest()]
report = {"files": files, "count": len(files), "bytes": sum(item[0] for item in files.values())}
if sys.argv[2] == "write":
    manifest.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
else:
    assert sys.argv[2] == "verify"
    assert json.loads(manifest.read_text()) == report
print(f'{report["count"]} files, {report["bytes"]} bytes, '
      f'manifest SHA-256 {hashlib.sha256(manifest.read_bytes()).hexdigest()}')
