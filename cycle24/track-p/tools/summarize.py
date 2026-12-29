"""Count program and definition outcomes for the same published inputs."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path


def load(path):
    variants = {}
    for line in path.read_text().splitlines():
        row = json.loads(line)
        table = variants.setdefault(row["variant"], {})
        assert row["subject"] not in table, row["subject"]
        table[row["subject"]] = row
    return variants


def verdict(row):
    return row["exit"], row["diagnostic"]


def proof_counts(subjects):
    counts = Counter()
    blockers = Counter()
    cycle21 = 0
    for name, row in subjects.items():
        if row["expected_exit"] != 0:
            continue
        definitions = row["definitions"]
        if row["specialized"] or len(definitions) < row["expected_definitions"]:
            counts["excluded"] += 1
            continue
        enough = all(kind != "needs-body" for _, kind, _ in definitions)
        counts["summary-program"] += enough
        cycle21 += enough and "/cycle21-r-originals:" in name
        for _, kind, diagnostic in definitions:
            counts[kind] += 1
            if kind == "needs-body":
                blockers[diagnostic] += 1
    return counts, blockers, cycle21


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("normal", type=Path)
    parser.add_argument("probe", type=Path)
    parser.add_argument("body", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    normal, probe, body = (load(path) for path in (args.normal, args.probe, args.body))
    original = normal["base-stock"]
    assert len(original) == 550
    assert Counter(r["exit"] for r in original.values()) == {0: 421, 3: 129}
    workload = [(name, table) for group in (normal, probe) for name, table in group.items()]
    workload += [(name + "-paired", table) for name, table in body.items()]
    with (args.out / "performance.tsv").open("w") as output:
        print("variant", "sources", "accepted", "refused", "other", "verdict_changes",
              "total_wall_seconds", "total_user_seconds", "total_system_seconds", "maximum_rss_kib",
              sep="\t", file=output)
        for name, table in workload:
            assert table.keys() == original.keys(), name
            assert all(table[key]["blob"] == source["blob"] for key, source in original.items()), name
            exits = Counter(row["exit"] for row in table.values())
            seconds = [round(sum(row[k] for row in table.values()), 3)
                       for k in ("wall_seconds", "user_seconds", "system_seconds")]
            changes = sum(verdict(source) != verdict(table[subj]) for subj, source in original.items())
            peak = max(row["peak_rss_kib"] for row in table.values())
            print(name, len(table), exits[0], exits[3], len(table) - exits[0] - exits[3],
                  changes, *seconds, peak, sep="\t", file=output)
    with (args.out / "definition-coverage.tsv").open("w") as output:
        print("variant", "stock_accepted", "summary_only_programs", "cycle21_summary_only_programs",
              "with_calls", "summary_only_definitions", "needs_body", "leaves", "excluded_programs",
              sep="\t", file=output)
        for name, table in probe.items():
            counts, blockers, cycle21 = proof_counts(table)
            print(name, 421, counts["summary-program"], cycle21, counts["told"] + counts["needs-body"],
                  counts["told"], counts["needs-body"], counts["leaf"], counts["excluded"],
                  sep="\t", file=output)
            (args.out / f"{name}-first-blockers.tsv").write_text(
                "diagnostic\tcount\n" + "".join(f"{label}\t{count}\n"
                                              for label, count in blockers.most_common()))
    with (args.out / "body-only-differences.tsv").open("w") as output:
        writer = csv.writer(output, delimiter="\t", lineterminator="\n")
        writer.writerow(["subject", "normal_exit", "normal_diagnostic", "body_exit", "body_diagnostic"])
        for key, row in body["bodies-only"].items():
            other = body["candidate-stock"][key]
            if verdict(row) != verdict(other):
                writer.writerow([key, *verdict(other), *verdict(row)])


if __name__ == "__main__":
    main()
