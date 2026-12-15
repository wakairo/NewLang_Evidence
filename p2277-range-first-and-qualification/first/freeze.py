"""Freeze the source and oracle before measuring the adopted main."""
from hashlib import sha256
import json
from pathlib import Path
import runpy
root = Path(__file__).resolve().parent
inputs = root / "frozen"
inputs.mkdir()
module = runpy.run_path(str(root / "ranges.py"))
rows = []
for name, text, expected in module["cases"]():
    data = text.encode()
    (inputs / (name + ".pank")).write_bytes(data)
    rows.append({"id": name, "expected": expected, "bytes": len(data),
                 "sha256": sha256(data).hexdigest()})
(root / "oracle.json").write_text(json.dumps(rows, indent=2) + "\n")
print(f"Frozen {len(rows)} cases")
print(sha256((root / "oracle.json").read_bytes()).hexdigest())
