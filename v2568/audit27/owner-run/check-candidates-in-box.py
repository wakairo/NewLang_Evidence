from pathlib import Path
import hashlib
import json
import sys

sys.path.insert(0, "/fixed")
from verify import measure, OBSERVED_BINARY

cli = Path("/compiler/newlangc")
identity=hashlib.sha256(cli.read_bytes()).hexdigest()
assert identity==OBSERVED_BINARY
raw = {"newlangc_sha256": identity, "arms": {}}
for arm, ext in (("c","c"),("pank","nl")):
    source = Path(f"/candidates/candidate.{ext}").read_text()
    row = measure(cli, Path("/out"), arm, source, "after")
    assert row["oracle"]["cases"] == row["oracle"]["accepted"] == 480
    assert not row.get("c_analyzer_findings") and not row.get("pank_diagnostics")
    raw["arms"][arm] = row
Path("/out/observations.json").write_text(json.dumps(raw, indent=2) + "\n")
print("Two owner candidates met the fixed ABI, allocation and output oracle.")
