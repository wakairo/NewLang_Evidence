import hashlib
import json
from pathlib import Path
import sys


mode, directory = sys.argv[1:]
root = Path(directory)
manifest = root / "manifest.json"
qualification = json.loads((root / "final/qualification.json").read_text())
items = []
for path in sorted(root.rglob("*")):
    assert not path.is_symlink() and (path.is_file() or path.is_dir())
    if path.is_file() and path != manifest:
        data = path.read_bytes()
        items.append({"path": path.relative_to(root).as_posix(), "bytes": len(data),
                      "sha256": hashlib.sha256(data).hexdigest()})
report = {
    "owner": "P6", "issue": 2212, "base": qualification["base"],
    "candidate": qualification["head"], "candidate_tree": qualification["tree"],
    "files": len(items), "bytes": sum(x["bytes"] for x in items), "members": items,
}
if mode == "write":
    assert not manifest.exists()
    manifest.write_text(json.dumps(report, indent=2) + "\n")
else:
    assert mode == "verify" and json.loads(manifest.read_text()) == report
print("members", report["files"], "bytes", report["bytes"],
      "manifest_sha256", hashlib.sha256(manifest.read_bytes()).hexdigest())
