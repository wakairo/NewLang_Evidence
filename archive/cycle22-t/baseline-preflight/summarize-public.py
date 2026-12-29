"""Summarize frozen public rows, comparing only identical sources when given a candidate."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path


MODES = ("check", "emit")


def read(path):
    with path.open() as stream:
        pairs = [(row["group"], row["name"], row) for row in map(json.loads, stream)]
    rows = {(group, name): row for group, name, row in pairs}
    if not rows or len(rows) != len(pairs):
        raise ValueError(f"Empty or duplicate measurement rows: {path}")
    return rows


def stats(records):
    by_status = defaultdict(list)
    for record in records:
        by_status[record["outcome"]].append(record)
    return {outcome: {"n": len(items),
                      "wall_s": round(sum(item["wall_s"] for item in items), 3),
                      "cpu_s": round(sum(item["cpu_s"] for item in items), 3),
                      "peak_rss_kib": max(item["peak_rss_kib"] for item in items)}
            for outcome, items in sorted(by_status.items())}


def observations(rows):
    families = defaultdict(list)
    for row in rows.values():
        families[row["group"].split("/")[0]].append(row)
    measures = {family: {mode: stats(row[mode] for row in group) for mode in MODES}
                for family, group in families.items()}
    pairs = Counter((row["group"].split("/")[0], row["check"]["outcome"], row["emit"]["outcome"])
                    for row in rows.values())
    expected_bad = {key: row for key, row in rows.items() if row["oracle"]["kind"] == "bad"}
    expected_loc = {key: row for key, row in rows.items() if row["oracle"]["kind"] in {"bad", "editing"}}
    issues = {mode: {
        "bad_acceptances": [key for key, row in expected_bad.items() if row[mode]["outcome"] == "accept"],
        "bad_unclassified": [key for key, row in expected_bad.items() if row[mode]["outcome"] not in {"accept", "reject"}]
    } for mode in MODES}
    locations = Counter()
    for row in expected_loc.values():
        oracle = row["oracle"]
        start, end = oracle.get("lines", [oracle.get("line", 0)] * 2)
        if not start:
            continue
        family = row["group"].split("/")[0]
        for mode in MODES:
            loc = row[mode]["first_error"]
            locations[family, mode, "n"] += 1
            if loc and loc["line"] is not None and start <= loc["line"] <= end:
                locations[family, mode, "hit"] += 1
    r40 = [row for row in rows.values() if row["group"].startswith("r21/")]
    return {
        "rows": len(rows), "families": measures,
        "outcome_pairs": [{"family": family, "check": a, "emit": b, "n": count}
                          for (family, a, b), count in sorted(pairs.items())],
        "expected_reject_count": len(expected_bad), "expected_reject_issues": issues,
        "first_error_locations": [{"family": family, "mode": mode, "n": locations[family, mode, "n"],
                                   "hit": locations[family, mode, "hit"]}
                                  for family, mode in sorted({(family, mode) for family, mode, _ in locations})],
        "declared_entry_acceptance_mismatch": [key for key, row in rows.items()
                                              if (row["declared_main"] or row["declared_export"])
                                              and (row["check"]["rc"] == 0) != (row["emit"]["rc"] == 0)],
        "successful_emit_without_c": [key for key, row in rows.items()
                                      if row["emit"]["rc"] == 0 and not row["emit"]["c_present"]],
        "r40_native": {"matches": sum(row.get("native", {}).get("oracle_match", False) for row in r40),
                       "runs": sum("native" in row for row in r40),
                       "failures": [row["name"] for row in r40 if "native" in row and not row["native"]["oracle_match"]]}
    }


def comparison(old, new):
    if set(old) != set(new) or any(old[key]["sha256"] != new[key]["sha256"] for key in old):
        raise ValueError("The fixed inputs in the two measurements differ")
    values = {}
    for mode in MODES:
        families = defaultdict(list)
        for key in old:
            a, b = old[key][mode], new[key][mode]
            if a["outcome"] == b["outcome"]:
                families[(key[0].split("/")[0], a["outcome"])].append((a, b))
        values[mode] = {
            "lost_acceptance": [key for key in old if old[key][mode]["rc"] == 0 and new[key][mode]["rc"] != 0],
            "gained_acceptance": [key for key in old if old[key][mode]["rc"] != 0 and new[key][mode]["rc"] == 0],
            "first_diagnostic_changed": [key for key in old
                                         if old[key][mode]["first_diagnostic"] != new[key][mode]["first_diagnostic"]],
            "matched_outcome_totals": [{"family": family, "outcome": outcome, "n": len(pairs),
                                        "old": stats(pair[0] for pair in pairs)[outcome],
                                        "new": stats(pair[1] for pair in pairs)[outcome]}
                                       for (family, outcome), pairs in sorted(families.items())]
        }
    return values


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("measurement", type=Path)
    parser.add_argument("--baseline", type=Path)
    args = parser.parse_args()
    current = read(args.measurement)
    data = observations(current)
    if args.baseline:
        data["against_baseline"] = comparison(read(args.baseline), current)
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
