import argparse
from collections import Counter
import csv
from pathlib import Path
import re
import subprocess


def check(compiler, source):
    return subprocess.run(
        [compiler, "--check", source], capture_output=True, text=True,
        errors="replace", timeout=90,
    )


def observe(ordinary, instrumented, source, expected):
    normal = check(ordinary, source)
    probe = check(instrumented, source)
    records = re.findall(r"(?m)^PROBE (\S+) (told|needs-body|leaf) (\S+)$", probe.stderr)
    needs_body = [name for name, kind, _ in records if kind == "needs-body"]
    diagnostic = re.search(r"error\([^\n]*?\)\[([^\]]+)\]", normal.stderr)
    if normal.returncode != probe.returncode:
        decision = "observer_differs"
    elif normal.returncode != 0:
        decision = "rejected" if normal.returncode == 3 else "unmeasured"
    elif expected != "accept":
        decision = "accepted_control"
    elif "PROBE-SPECIALIZED" in probe.stderr.splitlines():
        decision = "excluded_specialized"
    elif not records:
        decision = "unmeasured"
    else:
        decision = "body_used" if needs_body else "summary_only"
    return {
        "source": source.name,
        "spec_expected": expected,
        "ordinary_exit": normal.returncode,
        "instrumented_exit": probe.returncode,
        "first_code": diagnostic.group(1) if diagnostic else "-",
        "decision": decision,
        "needs_body": " ".join(needs_body),
        "definitions": " ".join(f"{name}:{state}:{reason}" for name, state, reason in records),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("ordinary", type=Path)
    parser.add_argument("instrumented", type=Path)
    parser.add_argument("oracle", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with (args.oracle / "ORACLE.tsv").open() as file:
        rows = [observe(args.ordinary, args.instrumented, args.oracle / row["source"],
                        row["expected_specification"])
                for row in csv.DictReader(file, delimiter="\t")]
    with args.output.open("w", newline="") as file:
        writer = csv.DictWriter(file, rows[0].keys(), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    for expected in ("accept", "reject", "deferred"):
        population = [row for row in rows if row["spec_expected"] == expected]
        print(expected, len(population), dict(Counter(row["decision"] for row in population)))


if __name__ == "__main__":
    main()
