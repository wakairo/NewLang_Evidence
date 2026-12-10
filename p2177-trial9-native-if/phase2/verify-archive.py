"""Independently validate an ordinary Git restore against its fixed manifest."""
import hashlib
import json
from pathlib import Path
import stat
import sys

original, restored = map(Path, sys.argv[1:])
manifest = (original / "manifest.json").read_bytes()
assert (restored / "manifest.json").read_bytes() == manifest
expected = json.loads(manifest)
actual = {}
for path in sorted(restored.rglob("*")):
    mode = path.lstat().st_mode
    if stat.S_ISDIR(mode):
        continue
    assert stat.S_ISREG(mode), path
    name = path.relative_to(restored).as_posix()
    if name == "manifest.json":
        continue
    data = path.read_bytes()
    actual[name] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
assert actual.keys() == expected.keys()
assert actual == expected
print(json.dumps({
    "members_checked": len(actual), "bytes_checked": sum(row["bytes"] for row in actual.values()),
    "maximum_member_bytes": max(row["bytes"] for row in actual.values()),
    "manifest_sha256": hashlib.sha256(manifest).hexdigest(),
}, indent=2))
