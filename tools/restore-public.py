"""Reconstruct and verify the public 550-input inventory from exact Git objects."""
import argparse
import csv
import hashlib
from pathlib import Path
import re
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("repository", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
inventory = Path(__file__).resolve().parents[1] / "sources"

def git(*arguments):
    return subprocess.check_output(["git", "-C", str(args.repository), *arguments])

args.output.mkdir()
commits = dict(line.split("\t") for line in
               (inventory / "historical-sources.tsv").read_text().splitlines())
with (inventory / "historical-inputs.tsv").open() as evidence:
    rows = list(csv.DictReader(evidence, delimiter="\t"))
assert len(rows) == len({row["blob"] for row in rows}) == 550
for row in rows:
    label, path = row["subject"].split(":", 1)
    cycle = re.search(r"cycle(\d+)", label)[1]
    source = f"{commits[cycle]}:{path}"
    assert git("rev-parse", source).decode().strip() == row["blob"], source
    contents = git("show", source)
    assert hashlib.sha256(contents).hexdigest() == row["sha256"], source
    (args.output / (row["blob"][:16] + ".nl")).write_bytes(contents)
print("550 public paths, Git blobs and SHA-256 verified")
