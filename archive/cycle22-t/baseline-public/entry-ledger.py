"""Record the provenance of CHECK/C acceptance differences on identical public inputs."""

import argparse
from collections import Counter
import json
from pathlib import Path


NON_EXECUTABLE_MAINS = {
    ("fixed/repository", "tests--p1699--source--scalar-product"): "main returns usize",
    ("fixed/repository", "tests--p2324--source--invalid-entry"): "main takes an argument",
    ("fixed/repository", "tests--p685--nonunit_entry"): "main returns u8",
    ("fixed/repository", "tests--p688--main_u8"): "main returns u8",
}


def load(path):
    rows = {}
    with path.open() as stream:
        for row in map(json.loads, stream):
            key = (row["group"], row["name"])
            if key in rows:
                raise ValueError(f"Duplicate row: {key}")
            rows[key] = row
    return rows


def accepts(row, mode):
    return row[mode]["rc"] == 0


def is_gap(row):
    return accepts(row, "check") != accepts(row, "emit")


def result(run):
    return {key: run[key] for key in ("outcome", "rc", "first_diagnostic", "first_error")}


def describe(key, row):
    emit = row["emit"]
    code = emit["first_error"]["code"] if emit["first_error"] else None
    library = row["declared_export"] or row["declared_extern"]
    route = "--emit-c-library" if library else "--emit-c17-to"
    if library and row["declared_extern"]:
        route += " --c-header e.h"
    origin = "declared entry requires review"
    if key in NON_EXECUTABLE_MAINS:
        origin = NON_EXECUTABLE_MAINS[key]
    elif library and not row["declared_export"]:
        origin = "extern declaration without a C export"
    elif not library and not row["declared_main"]:
        origin = "unit without an executable main"
    stage = {"P3-UNKNOWN-CALLEE": "call resolution in the executable emission path",
             "C17-ENTRY-SIGNATURE": "C17 executable entry validation",
             "V1-BACKEND-UNSUPPORTED": "backend result during executable emission",
             "EXPORT-NONE": "C library export validation"}.get(code, "other diagnostic or exit")
    return {"group": key[0], "name": key[1], "sha256": row["sha256"],
            "entry_origin": origin, "generation_route": route, "diagnostic_stage": stage,
            "direction": "CHECK accepts" if accepts(row, "check") else "C generation accepts",
            "check": result(row["check"]), "emit": result(emit)}


def summary(records):
    groups = Counter((row["entry_origin"], row["generation_route"], row["diagnostic_stage"])
                     for row in records)
    return [{"entry_origin": origin, "generation_route": route, "diagnostic_stage": stage, "rows": n}
            for (origin, route, stage), n in sorted(groups.items())]


def against(old, new):
    if not set(new) <= set(old) or any(old[key]["sha256"] != new[key]["sha256"] for key in new):
        raise ValueError("The candidate measurement uses a different public input")
    previous = {key: describe(key, old[key]) for key in new if is_gap(old[key])}
    current = {key: describe(key, row) for key, row in new.items() if is_gap(row)}
    common = set(previous) & set(current)
    return {
        "matched_inputs": len(new), "unmeasured_baseline_inputs": len(old) - len(new),
        "baseline_gaps_in_the_subset": len(previous), "candidate_gaps": len(current),
        "introduced": [record for key, record in current.items() if key not in previous],
        "resolved": [record for key, record in previous.items() if key not in current],
        "existing_changed": [{"baseline": previous[key], "candidate": current[key]}
                             for key in sorted(common) if previous[key] != current[key]],
        "existing_identical": sum(previous[key] == current[key] for key in common),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("baseline", type=Path)
    parser.add_argument("--candidate", type=Path)
    args = parser.parse_args()
    baseline = load(args.baseline)
    records = [describe(key, row) for key, row in baseline.items() if is_gap(row)]
    if args.candidate:
        data = against(baseline, load(args.candidate))
    else:
        data = {"baseline_inputs": len(baseline), "baseline_gaps": len(records),
                "summary": summary(records), "rows": records}
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
