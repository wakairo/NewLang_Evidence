import hashlib
import json
from pathlib import Path
import sys


command, location = sys.argv[1:]
root = Path(location)
manifest = root / "manifest.json"
qualification = json.loads((root / "final/qualification.json").read_text())
receipt = {
    "issue": 2204,
    "owner": "P6",
    "prior_archive": "30d702fda4f1f88f92b3a415b72fd67d2c522457",
    "base": qualification["base"],
    "candidate": qualification["head"],
    "members": [],
}
for path in sorted(root.rglob("*")):
    assert not path.is_symlink() and (path.is_dir() or path.is_file())
    if path.is_file() and path != manifest:
        data = path.read_bytes()
        receipt["members"].append({"path": path.relative_to(root).as_posix(),
                                   "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
receipt["files"] = len(receipt["members"])
receipt["bytes"] = sum(item["bytes"] for item in receipt["members"])
if command == "write":
    assert not manifest.exists()
    manifest.write_text(json.dumps(receipt, indent=2) + "\n")
else:
    assert command == "verify" and json.loads(manifest.read_text()) == receipt
print("members", receipt["files"], "bytes", receipt["bytes"],
      "manifest_sha256", hashlib.sha256(manifest.read_bytes()).hexdigest())
