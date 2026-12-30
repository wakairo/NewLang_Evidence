#!/usr/bin/env python3
"""Compare the published advisor comparison, selection and fixed ordinary verdicts."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import re

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("check_json", type=Path)
args = parser.parse_args()
root = Path(__file__).resolve().parent
checks = json.loads(args.check_json.read_text(encoding="utf-8"))["inputs"]
published = {}
for line in (root / "observations/advisor-fixed-probes.txt").read_text(encoding="utf-8").splitlines():
    if line.startswith("## "):
        cohort = line.split()[1]
        continue
    name, code = re.match(r"(\w+) old=\d+ new=(\d+)", line).groups()
    key = f"advisor/{cohort}/{name}.nl"
    published[key] = int(code)
    assert checks[key]["check"]["exit"] == published[key], key

with (root / "pair-scope.tsv").open(encoding="utf-8") as stream:
    scope = list(csv.DictReader(stream, delimiter="\t"))

with (root / "observations/c788-pairs.tsv").open("w", encoding="utf-8", newline="") as stream:
    out = csv.writer(stream, delimiter="\t", lineterminator="\n")
    out.writerow(["pair", "ptr_expected", "ptr_exit", "ptr_code", "heap_expected",
                  "heap_exit", "heap_code"])
    comparable = Counter()
    total = Counter()
    for row in scope:
        name = row["pair"]
        ptr = checks[f"advisor/own/{name}.nl"]["check"]
        heap = checks[f"advisor/heap/{name}.nl"]["check"]
        out.writerow([name, row["ptr_admissible"], ptr["exit"], ptr["code"],
                      row["heap_admissible"], heap["exit"], heap["code"]])
        for owner, observation in (("ptr", ptr), ("heap", heap)):
            okay = observation["exit"] == 0
            total[owner] += okay
            if row["ptr_admissible"] == row["heap_admissible"] == "yes":
                comparable[owner] += okay

assert len(published) == 42 and len(scope) == 18
assert total == {"ptr": 6, "heap": 17}
assert comparable == {"ptr": 6, "heap": 17}
assert sum(row["heap_admissible"] == "yes" for row in scope) == 17
assert all(row["ptr_admissible"] == "yes" for row in scope)
assert sum(value != 0 for key, value in published.items() if "/9" in key) == 6
print("42 fixed CHECK verdicts matched. Ptr 6/18, HeapArray 17/18 raw.")
print("Comparable selected pairs: ptr 6/17, HeapArray 17/17. Six negative controls rejected.")
