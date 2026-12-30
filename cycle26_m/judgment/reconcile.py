#!/usr/bin/env python3
"""Check the cycle 26 summary ledger and the six observed ordinary verdicts."""

import argparse
import ast
from collections import Counter
import csv
import json
from pathlib import Path


def read_table(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("cycle25_classifications", type=Path, help="fixed classified-definitions.tsv")
parser.add_argument("normal_log", type=Path, help="fixed observed/checks.json")
args = parser.parse_args()
home = Path(__file__).resolve().parent
normal = json.loads(args.normal_log.read_text(encoding="utf-8"))
paths = {
    f"{entry['branch']}:{entry['remote_path']}": entry["local_path_under_controls"]
    for entry in read_table(home / "archive-inputs.tsv")
}
prior = {
    (entry["subject"].split(":", 1)[1], entry["definition"]): entry
    for entry in read_table(args.cycle25_classifications)
}
lines = (home / "advisor-needs-body.txt").read_text(encoding="utf-8").splitlines()
assert lines[0] == "inputs 550 accepted 421 no body 411"
remaining = {}
count = 0
for line in lines[1:]:
    path, record = line.split(" ", 1)
    for name, diagnostic in ast.literal_eval(record):
        assert remaining.setdefault((path, name), diagnostic) == diagnostic
        count += 1
assert count == 30
assert len(remaining) == 24
assert len(prior) == 40
removed = prior.keys() - remaining.keys()
assert len(removed) == 16
assert all(prior[key]["category"] == "B" for key in removed)
assert all("takes a heap array" in prior[key]["advisor_attribution"] for key in removed)

claimed = {}
for row in read_table(home / "lower-bound-19.tsv"):
    key = (row["subject"].split(":", 1)[1], row["definition"])
    assert key not in claimed
    assert row["blob"] == prior[key]["blob"]
    assert row["normal_check_exit"] == "0"
    assert normal[paths[row["subject"]]]["check"]["exit"] == 0
    claimed[key] = row["no_body_first_stop"]
assert claimed == {key: remaining[key] for key in remaining if prior[key]["category"] == "A"}
assert len(claimed) == 19 and len(paths) == 6
print(f"{count} no-body observations, {len(remaining)} distinct; {len(removed)} removed from B")
print("Remaining by cycle 25 class:", dict(sorted(Counter(prior[key]["category"] for key in remaining).items())))
print(f"{len(claimed)} required definitions across {len(paths)} ordinary CHECK successes")
