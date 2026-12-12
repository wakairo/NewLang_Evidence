import hashlib
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET


directory = Path(sys.argv[1])
head, tree, parent = (directory / "identity.txt").read_text().splitlines()
base = "4b45eaff1ed4c0cb9e8a62074af75e7e5c6322d0"


def ctest(name, expected):
    report = ET.parse(directory / f"{name}.xml").getroot()
    cases = report.findall("testcase")
    assert len(cases) == expected
    assert all(c.find("failure") is None and c.find("skipped") is None
               for c in cases)
    tests = {c.attrib["name"]: c for c in cases}
    assert len(tests) == expected
    sweeps = {}
    for case in ("u8-ok", "usize-err"):
        output = tests[f"p2204_result_{case}_oom.unit"].findtext("system-out")
        assert "zero_partial_C=PASS recovery=PASS" in output and "internal=0" in output
        sweeps[case] = int(re.search(r"positions=(\d+) ", output)[1])
    return {"passed": len(tests), "oom_positions": sweeps}


native = {}
for tool in ("gcc", "clang"):
    for opt in ("O0", "O2"):
        name = f"{tool}-{opt}"
        log = (directory / f"{name}.log").read_text()
        passed = re.findall(r"^(\S+) [0-9a-f]{64} tag=(\d) payload=(\d+) continuation=(\d)$",
                            log, flags=re.M)
        rejected = re.findall(r"^(\S+) (\S+) stdout=0 named unchanged .*rollback=PASS",
                              log, flags=re.M)
        assert len(passed) == 7 and len(rejected) == 5
        native[name] = {
            "measured": {case: {"tag": int(tag), "payload": int(value),
                                "acknowledge_calls": int(continuation)}
                         for case, tag, value, continuation in passed},
            "rejected": dict(rejected),
        }

diff = (directory / "change.patch").read_bytes()
summary = {
    "head": head, "tree": tree, "ordered_parents": [parent],
    "first_base": base,
    "first_candidate": parent,
    "full_frontend": ctest("full", 1492),
    "selected_address_leak": ctest("address", 23),
    "selected_undefined": ctest("undefined", 23),
    "strict_gcc_clang": native,
    "additional_clang_O2": (directory / "extra/final-adjacent.log").read_text().splitlines()[-6:],
    "diff": {"paths": len((directory / "paths.txt").read_text().splitlines()),
             "bytes": len(diff), "sha256": hashlib.sha256(diff).hexdigest()},
}
(directory / "qualification.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps({key: summary[key] for key in ("full_frontend", "selected_address_leak",
                                               "selected_undefined", "diff")}))
