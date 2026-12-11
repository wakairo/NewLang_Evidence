"""Check which exact candidate tests passed in CTest or in their exact replay."""
import json
from pathlib import Path
import re

root = Path(__file__).resolve().parent
inventory = json.loads((root / 'release-qualified-inventory.json').read_text())
registered = {test['name'] for test in inventory['tests']}
log = (root / 'release-qualified-ctest.log').read_text()
pattern = r'^\s*\d+/\d+\s+Test\s+#\d+:\s+(\S+)\s+\.+\s*(Passed|\*\*\*[^\n]+)'
results = {m[1]: m[2].strip() for m in re.finditer(pattern, log, re.MULTILINE)}
passed = {name for name, outcome in results.items() if outcome == 'Passed'}
replay_paths = sorted((root / 'qualification-replays').glob('*/receipt.json'))
replay_paths += [root / 'p1738-qualified-pinned-replay/receipt.json']
replayed = {}
for path in replay_paths:
    record = json.loads(path.read_text())
    if record['status'] == 0:
        replayed[record['name']] = record['seconds']
assert results.keys() <= registered
assert replayed.keys() <= results.keys() - passed
left = sorted(registered - passed - replayed.keys())
print(json.dumps(dict(registered=len(registered), first_passes=len(passed),
                      exact_replay_passes=replayed, pending_or_failed=len(left),
                      first_nonpasses={name: status for name, status in results.items()
                                       if name not in passed},
                      started=len(results), all_observed_pass=not left), indent=2))
