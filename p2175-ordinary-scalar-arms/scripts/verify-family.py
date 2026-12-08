"""Keep earlier source outcomes distinct from the mixed validator repair."""

import json
from pathlib import Path
import sys


before, after = (json.loads(Path(path).read_text()) for path in sys.argv[1:])
assert before.keys() == after.keys()
repaired = []
refused = []
for name, original in before.items():
    observed = after[name]
    for field in ("source_bytes", "source_sha256", "status", "stdout_bytes"):
        assert original[field] == observed[field], (name, field, original, observed)
    if original["status"] == 0:
        assert original["observer"]["status"] == observed["observer"]["status"] == 0
        assert len(original["observations"]) == len(observed["observations"]) == 2
        for initial, final in zip(original["observations"], observed["observations"]):
            assert "issued=1 status=3 " in initial
            assert final == initial.replace("issued=1 status=3 ", "issued=1 status=0 ", 1)
        repaired.append(name)
    else:
        assert original["status"] == 3
        assert original["first_diagnostic"].partition("error(")[2]
        assert original["first_diagnostic"].partition("error(")[2] == (
            observed["first_diagnostic"].partition("error(")[2]
        )
        refused.append(name)
print(f"{len(repaired)} repaired accepted inputs: {', '.join(repaired)}")
print(f"{len(refused)} original source refusals: {', '.join(refused)}")
