"""Replay the native observations for the measured historical coverage rows."""
from pathlib import Path
import json
import runpy
import sys

host, compiler, label = sys.argv[1:]
coverage = runpy.run_path("tests/p2177/if_coverage.py")
origin = Path(__file__).resolve().parent
rows = [json.loads(r) for r in (origin / "first-results.jsonl").read_text().splitlines()]
completed = 0
for row in rows:
    key = row["case"]
    if key.startswith("p1592") or row["base"]["c17"] == 0 or row["current"]["c17"] != 0:
        continue
    group, name = key.split("-", 1)
    case = origin / key
    folder = case / label
    folder.mkdir()
    source = folder / f"{name}.nl"
    source.write_bytes((case / f"{key}.nl").read_bytes())
    assert coverage["observe"](group, source, folder, compiler, host, "none")
    completed += 1
assert completed == 34
print(f"Historical IF coverage: {completed} fixed cases and their branch contrasts PASS")
