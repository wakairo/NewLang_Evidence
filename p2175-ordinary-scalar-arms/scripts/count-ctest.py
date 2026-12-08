"""Compare an exact CTest selection to the observed JUnit outcome."""
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

selection, junit, output = (Path(path) for path in sys.argv[1:])
expected = selection.read_text().splitlines()
cases = list(ET.parse(junit).iter("testcase"))
names = [case.attrib["name"] for case in cases]
skipped = sorted(case.attrib["name"] for case in cases if case.find("skipped") is not None)
failed = sorted(case.attrib["name"] for case in cases
                if case.find("failure") is not None or case.find("error") is not None)
result = {
    "selected": len(expected),
    "observed": len(names),
    "missing": sorted(set(expected) - set(names)),
    "unexpected": sorted(set(names) - set(expected)),
    "duplicates": len(names) - len(set(names)),
    "skipped": skipped,
    "failed": failed,
}
output.write_text(json.dumps(result, indent=2) + "\n")
print(result)
assert len(expected) == len(names) and not any(list(result.values())[2:])

