"""Reconcile a missing indirect build target with its isolated retest."""

import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


selection, output = map(Path, sys.argv[1:])
selected = selection.read_text().splitlines()
first = list(ET.parse(output / "junit.xml").iter("testcase"))
retried = list(ET.parse(output / "indirect-retest-junit.xml").iter("testcase"))
first_names = [case.attrib["name"] for case in first]
assert len(set(first_names)) == len(first_names)
assert set(first_names) == set(selected) and len(first_names) == len(selected)
assert not any(case.find("skipped") is not None for case in first)
failed = [case for case in first
          if case.find("failure") is not None or case.find("error") is not None]
indirect_test = "p990_new_native.integration"
assert [case.attrib["name"] for case in failed] == [indirect_test]
first_log = (output / "ctest.log").read_text()
assert "FileNotFoundError" in first_log and "/p990_oom" in first_log
assert [case.attrib["name"] for case in retried] == [indirect_test]
assert (output / "indirect-retest.status").read_text().strip() == "0"
assert not any(retried[0].find(outcome) is not None for outcome in ["skipped", "failure", "error"])
result = {
    "selected": len(selected),
    "observed": len(first_names),
    "first_passed": len(first_names) - len(failed),
    "first_failed": [indirect_test],
    "isolated_passed": [indirect_test],
    "missing": [],
    "unexpected": [],
    "duplicates": 0,
    "skipped": [],
    "failed": [],
}
(output / "execution.json").write_text(json.dumps(result, indent=2) + "\n")
print(result)
