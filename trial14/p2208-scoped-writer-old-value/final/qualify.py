"""Summarize the measured fixed-head runs while retaining their raw reports."""

import hashlib
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET


root = Path(sys.argv[1])
first, final = root / "first", root / "final"
head, tree, parent = (final / "identity.txt").read_text().splitlines()


def digest(path):
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def test_result(run, count):
    records = ET.parse(final / f"{run}.xml").getroot().findall("testcase")
    assert len(records) == count
    assert all(x.find("failure") is None and x.find("skipped") is None for x in records)
    by_name = {case.attrib["name"]: case for case in records}
    assert len(by_name) == count
    positions = {}
    for index in (0, 1):
        case = by_name[f"p2208_writer_result_bound-{index}_oom.unit"]
        msg = case.findtext("system-out")
        assert "zero_partial_C=PASS recovery=PASS" in msg and "internal=0" in msg
        positions[f"bound-{index}"] = int(re.search(r"positions=(\d+) ", msg)[1])
    return {"passed": count, "oom_positions": positions}


expected = json.loads((first / "oracle.json").read_text())
native = {}
for compiler in ("gcc", "clang"):
    for opt in ("O0", "O2"):
        name = f"{compiler}-{opt}"
        msg = (final / f"{name}.log").read_text()
        cases = re.findall(r"^(\S+) (\w{64}) index=(\d) old=(\d+) current=(\d+) "
                           r"sibling=(\d+) changes=1 scope=closed$", msg, flags=re.M)
        native[name] = {
            case: dict(sha256=sha, index=int(index), old=int(old), current=int(new),
                       sibling=int(other), changes=1, scope="closed")
            for case, sha, index, old, new, other in cases
        }
        assert len(native[name]) == 5 and msg.count("no-clobber=PASS") == 5
        assert "incompatible-width rejected" in msg and msg.count("rollback=PASS") == 2
        for case in ("bound-0", "bound-1", "call-tail-0", "call-tail-1"):
            row = native[name][case]
            assert row["sha256"] == expected[case]["sha256"]
            assert row["index"] == expected[case]["field_index"]
            assert [row["old"], row["current"], row["sibling"]] == expected[case]["old_new_sibling"]

for index in (0, 1):
    case = f"bound-{index}"
    old, new = first / "raw" / case, final / "raw" / case
    assert (old / "check.status").read_text().strip() == "0"
    assert (old / "stdout-c17.status").read_text().strip() == "4"
    assert (new / "stdout-c17.status").read_text().strip() == "0"
    assert (new / "stdout-c17.stdout").read_bytes() == (new / "existing.c").read_bytes()
    assert "status=3" in (first / f"probe-{case}.stdout").read_text()
    case = f"call-tail-{index}"
    assert ((first / "raw" / case / "stdout-c17.stdout").read_bytes()
            == (final / "raw" / case / "stdout-c17.stdout").read_bytes())

inventory = json.loads((final / "ctest-inventory.json").read_text())["tests"]
assert len(inventory) == 1497
named_oom = json.loads((final / "named-oom/report.json").read_text())
for case in ("bound-0", "bound-1"):
    assert named_oom[case]["source_sha256"] == expected[case]["sha256"]
    assert named_oom[case]["census"] == 757 and len(named_oom[case]["positions"]) == 17
    assert named_oom[case]["destinations"] == ["existing", "absent"]
report = {
    "base": parent, "head": head, "tree": tree, "ordered_parents": [parent],
    "old_compiler": digest(first / "newlangc"),
    "patch": digest(final / "patch.diff") | {"paths": len((final / "paths.txt").read_text().splitlines())},
    "full_frontend": test_result("full", 1497),
    "address_leak": test_result("address", 15),
    "undefined": test_result("undefined", 15),
    "strict_c17_native": native,
    "named_oom": named_oom,
}
(final / "qualification.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps({k:v for k,v in report.items() if k != "strict_c17_native"}, indent=2))
