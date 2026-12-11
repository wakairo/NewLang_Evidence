"""Join the exact CTest pass list with registered-command recovery receipts."""
import json
from pathlib import Path
import re

raw = Path("raw/route-61034a5")
inventory = {row["name"] for row in json.loads((raw / "ctest-inventory.json").read_bytes())["tests"]}
log = (raw / "ctest.log").read_text()
assert "Total Test time (real)" in log
rows = re.findall(r"^\s*\d+/1485 Test\s+#\d+: (\S+) +\.+\s*(Passed|\*\*\*Failed) +[\d.]+", log, re.M)
assert len(rows) == len(inventory)
assert {name for name, _ in rows} == inventory
passed = {name for name, result in rows if result == "Passed"}
failed = inventory - passed
retried = {}
for path in raw.glob("*-fresh.json"):
    result = json.loads(path.read_bytes())
    if result["name"] in failed:
        assert result["status"] == 0, result
        retried[result["name"]] = result["seconds"]
assert failed == retried.keys(), sorted(failed - retried.keys())
for name in failed:
    result = re.search(r"^\s*\d+/1485 Test\s+#\d+: " + re.escape(name) +
                       r" +\.+\*\*\*Failed[\s\S]*?(?=\n\n)", log, re.M)
    assert result and "FileExistsError" in result[0], name
summary = {"initial_passed":len(passed),"measured_passing":len(passed | retried.keys()),
           "fresh_replay_seconds":retried, "total":len(inventory)}
(raw / "final-suite-receipt.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps(summary, indent=2))

last = Path("release-final/Testing/Temporary/LastTest.log").read_bytes()
names = {b"p1045_two_original_native.integration", b"p1055_old_origin_0.integration",
         b"p1058_closed_h_0.integration", b"p1062_h_body_0.integration",
         b"p2175_ordinary_if_edges.integration", b"p2177_frozen_if_native.integration",
         b"p2186_entry_evidence.integration", b"p2186_ordinary_control.integration"}
sections = list(re.finditer(rb"^\d+/1485 Testing: ([\w.-]+)\n", last, re.M))
for index, match in enumerate(sections):
    if match[1] in names:
        following = sections[index+1].start() if index+1 < len(sections) else len(last)
        path = raw / (match[1].decode() + ".detail.log")
        path.write_bytes(last[match.start():following])
