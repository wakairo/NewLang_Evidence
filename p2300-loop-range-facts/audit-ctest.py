import json
from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
inventory = json.loads((root / "final-ctest-inventory.json").read_text())
expected = {t["name"] for t in inventory["tests"]}
text = (root / "final-ctest.log").read_text(errors="replace")
pattern = re.compile(r"^\s*\d+/\d+ Test\s+#\d+:\s+(\S+)\s+\.*\s+Passed\s", re.MULTILINE)
passed = pattern.findall(text)
missing = expected.difference(passed)
unexpected = set(passed).difference(expected)
if missing or unexpected or len(set(passed)) != len(passed):
    print("missing", sorted(missing))
    print("unexpected", sorted(unexpected))
    raise SystemExit(1)
print(f"{len(passed)} passed, {len(expected)} in final CTest inventory")
prefixes = ("p14_", "p605_", "p634_", "p1117_", "p1227_", "p2287_", "p2290_", "p2297_", "p2300_")
for name in sorted(n for n in expected if n.startswith(prefixes)):
    print(name)
