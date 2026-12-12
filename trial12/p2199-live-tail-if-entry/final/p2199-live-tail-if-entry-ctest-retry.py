import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


build, evidence, hold = map(Path, sys.argv[1:])
report = ET.parse(evidence / "full-ctest.xml").getroot()
cases = report.findall("testcase")
assert len(cases) == 1489 and len({case.attrib["name"] for case in cases}) == 1489
failed = {case.attrib["name"] for case in cases if case.find("failure") is not None}
assert not any(case.find("skipped") is not None for case in cases)
log = (evidence / "full-ctest.log").read_text()
inventory = json.loads((evidence / "full-inventory.json").read_text())["tests"]
tests = {test["name"]: test for test in inventory}
generated = {}
for row in re.split(r"\n\s*(?=Start\s+\d+:|\d+/1489 Test)", log):
    if "***" not in row:
        continue
    name = re.search(r"Test\s+#\d+:\s+(\S+)", row.splitlines()[0])[1]
    match = re.search(r"FileExistsError: \[Errno 17\] File exists: '([^']+)'", row)
    if match:
        generated[name] = Path(match[1])

if failed - generated.keys():
    raise SystemExit(f"Investigate before qualification: {sorted(failed - generated.keys())}")
assert failed == generated.keys()
rerun = set(failed)
for name, old in list(generated.items()):
    for test in inventory:
        other = test["name"]
        if other == name or str(old) not in test["command"]:
            continue
        props = {prop["name"]: prop["value"] for prop in test["properties"]}
        # A consumer of a failed census must run against the replacement.
        assert name in props.get("DEPENDS", []), (name, other)
        rerun.add(other)
        output = Path(test["command"][-1])
        assert output != old
        if output.exists():
            generated[other] = output

moves = []
for name, path in generated.items():
    assert str(path) in tests[name]["command"], (name, path)
    assert path.parent == build and path.is_dir() and not path.is_symlink()
    target = hold / path.name
    assert not target.exists()
    moves.append((name, path, target))
for name, path, target in moves:
    path.rename(target)
    print(f"{name}\t{path}\t{target}")
(evidence / "full-retry.names").write_text("".join(f"{name}\n" for name in sorted(rerun)))
