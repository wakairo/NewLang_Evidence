"""Compare a restored FIRST cohort to the original member manifest."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import sys

root = Path(sys.argv[1])
manifest = Path(sys.argv[2])
expected = {}
for record in manifest.read_text(encoding="utf-8").splitlines():
    digest, name = record.split("  ", 1)
    path = PurePosixPath(name)
    if (path.is_absolute() or ".." in path.parts or len(path.parts) < 2
            or path.parts[0] != "raw" or str(path) != name or name in expected):
        raise SystemExit(f"Bad or duplicate path: {name}")
    expected[name] = digest

members = {}
total = 0
for path in sorted((root / "raw").rglob("*")):
    details = path.lstat()
    if stat.S_ISDIR(details.st_mode):
        continue
    name = path.relative_to(root).as_posix()
    if not stat.S_ISREG(details.st_mode) or details.st_nlink != 1:
        raise SystemExit(f"Not an independent regular file: {name}")
    with path.open("rb") as handle:
        digest = hashlib.file_digest(handle, "sha256").hexdigest()
    if expected.get(name) != digest:
        raise SystemExit(f"Unexpected path or checksum mismatch: {name}")
    members[name] = {"bytes": details.st_size, "sha256": digest}
    total += details.st_size

if set(expected) != set(members):
    raise SystemExit(f"Missing members: {sorted(set(expected) - set(members))[:10]}")
if len(members) != int(sys.argv[3]):
    raise SystemExit("FIRST member count changed")
print(json.dumps({"files": len(members), "bytes": total, "members": members},
                 indent=2, sort_keys=True))
