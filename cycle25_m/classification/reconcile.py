#!/usr/bin/env python3
"""Verify the definition inventory against fixed Track P and advisor records."""

import argparse
from collections import Counter
import csv
import gzip
import json
from pathlib import Path


def table(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("probe_log", type=Path, help="published summary-probe-pair.jsonl.gz")
parser.add_argument("input_index", type=Path, help="published historical-inputs.tsv")
args = parser.parse_args()
root = Path(__file__).resolve().parent
classified = table(root / "classified-definitions.tsv")
index = {item["subject"]: item for item in table(args.input_index)}
with gzip.open(args.probe_log, "rt", encoding="utf-8") as stream:
    logs = [json.loads(row) for row in stream]
rows = Counter()
details = {}
for source in logs:
    if source["variant"] != "candidate-probe" or source["exit"] != 0:
        continue
    subject = source["subject"]
    blob = source["blob"]
    assert index[subject]["blob"] == blob
    for definition, result, diagnostic in source["definitions"]:
        if result == "needs-body":
            key = (subject, blob, definition)
            rows[key] += 1
            assert diagnostic == details.setdefault(key, diagnostic)

advisor = Counter()
for line in (root / "advisor-first-stop.txt").read_text(encoding="utf-8").splitlines():
    path, definition, diagnostic, *_ = line.split()
    if path.startswith(("good/", "changed/")):
        advisor[path, definition, diagnostic] += 1

claimed = {}
fixed_keys = set()
for row in classified:
    key = (row["subject"], row["blob"], row["definition"])
    assert key not in claimed
    claimed[key] = int(row["observations"])
    fixed_keys.add((row["blob"], row["definition"]))
    assert row["sha256"] == index[row["subject"]]["sha256"]
    assert row["first_stop"] == details[key]

assert rows == claimed
assert len(fixed_keys) == len(rows)
assert advisor == Counter(
    { (subject.split(":", 1)[1], definition, details[(subject, blob, definition)]): count
      for (subject, blob, definition), count in rows.items() }
)
assert {k: n for k, n in rows.items() if n > 1} == {
    (r["subject"], r["blob"], r["definition"]): int(r["observations"])
    for r in table(root / "duplicates.tsv")
}
print(f"{sum(rows.values())} observations from {len({k[0] for k in rows})} inputs")
print(f"{len(rows)} definitions after removing {sum(rows.values()) - len(rows)} repeat observations")
for category, count in sorted(Counter(row["category"] for row in classified).items()):
    print(f"{category}\t{count}")
