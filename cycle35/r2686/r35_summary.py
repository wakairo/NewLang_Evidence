from collections import Counter, defaultdict
from pathlib import Path
import json
import re
import sys

STAGES = ("check", "emit_c")
MODES = ("native", "asan", "ubsan")
ROOTS = (Path("/workspace/r2686"), Path("/workspace/r2686-t2"))
REVISION = "0c034f17153df6db67f4aaa82728d7339e9bcda1"
TRACKS = {
    "t1_start": ROOTS[0] / "measurement/baseline/run1",
    "t1_release": ROOTS[0] / f"measurement/release-{REVISION}/run1",
    "t2_release": ROOTS[1] / f"measurement/release-{REVISION}/run1",
}


def by_id(row):
    return f"{row['case']}-{row['form']}"


def accept(row, stage):
    return row[stage]["status"] == "ok" and (stage != "emit_c" or row[stage]["generated"])


def diagnostic(path):
    output = path.read_text(errors="replace").strip()
    output = re.sub(r"/workspace/r2686(?:-t2)?/originals/", "", output)
    return output


def summary(label, folder):
    data = json.loads((folder / "result.json").read_text())
    case_oracle = ROOTS[int(label.startswith("t2"))] / "originals/oracle.json"
    expected_cases = {c["identifier"]: c for c in json.loads(case_oracle.read_text())["cases"]}
    assert data["versions"]["revision"] == (REVISION if label.endswith("release")
                                              else "755ffe8b74492e5d4f9afc084d890b9df144df9f")
    rows = {by_id(row): row for row in data["rows"]}
    assert len(rows) == (18 if label.startswith("t2") else 44)
    result = {
        "versions": data["versions"],
        "stages": defaultdict(Counter),
        "pairs": defaultdict(Counter),
        "diagnostics": {},
        "execution": {mode: defaultdict(Counter) for mode in MODES},
        "deviations": [],
    }
    for name, row in rows.items():
        case = expected_cases[row["case"]]
        expected = row["expected"]
        measured = {stage: accept(row, stage) for stage in STAGES}
        result["stages"][expected]["programs"] += 1
        if case.get("late_only"):
            result["stages"]["late_negatives"]["programs"] += 1
        for stage, passed in measured.items():
            result["stages"][expected][stage + ("_accepted" if passed else "_rejected")] += 1
            if case.get("late_only"):
                result["stages"]["late_negatives"][stage + ("_accepted" if passed else "_rejected")] += 1
        if measured["check"] != measured["emit_c"]:
            result["stages"][expected]["mismatch"] += 1
        if expected == "reject" or not all(measured.values()):
            result["diagnostics"][name] = {
                "expected": expected, "oracle": case.get("expected_diagnostic", case["reason"]),
                "late_only": case.get("late_only"),
                "check": diagnostic(folder / name / "check.stderr"),
                "emit_c": diagnostic(folder / name / "emit.stderr"),
            }
        if expected == "reject":
            assert not row["native"], name
            continue
        for mode in MODES:
            counts = result["execution"][mode]
            counts["programs"]["eligible"] += 1
            for expected_outcome in case["outcomes"]:
                counts["oom" if expected_outcome["fail_at"] else "normal"]["planned"] += 1
            measured_mode = row["native"].get(mode)
            if not measured_mode:
                continue
            counts["programs"]["attempted_builds"] += 1
            if measured_mode["build"]["status"] == "ok":
                counts["programs"]["linked"] += 1
            else:
                result["deviations"].append((name, mode, "link", diagnostic(folder / name / f"link-{mode}.stderr")))
            for run in measured_mode["runs"]:
                which = "oom" if run["fail_at"] else "normal"
                bucket = counts[which]
                bucket["observed"] += 1
                if run["status"] == "ok" and run["stderr_empty"]:
                    bucket["clean_run"] += 1
                if run["matches_oracle"]:
                    bucket["oracle_match"] += 1
                else:
                    result["deviations"].append((name, mode, which, run))
                actual, intended = run["actual"], run["expected"]
                if isinstance(actual, dict):
                    if actual.get("value") == intended["value"]:
                        bucket["value_match"] += 1
                    if actual.get("allocation_attempts") == intended["allocation_attempts"]:
                        bucket["allocation_attempts_match"] += 1
                    actual_order = actual.get("free")
                    if isinstance(actual_order, list):
                        if len(actual_order) == len(intended["free"]):
                            bucket["free_count_match"] += 1
                        if actual_order == intended["free"]:
                            bucket["free_order_match"] += 1
    for pair in data["pairs"]:
        kinds = result["pairs"][pair["expected"]]
        kinds["total"] += 1
        kinds["check_agreed"] += int(pair["paired_check"])
        kinds["emit_c_agreed"] += int(pair["paired_emit_c"])
        kinds["both_stages_agreed"] += int(pair["paired_check"] and pair["paired_emit_c"])
        for mode in MODES:
            own_value = pair["paired_runs"][mode]
            if own_value is not None:
                kinds[f"{mode}_observed_pairs"] += 1
                kinds[f"{mode}_agreeing_pairs"] += int(own_value)
                kinds[f"{mode}_both_match_oracle"] += int(pair["both_match_oracle"][mode])
    return result, rows


def compare(a, b):
    changes = {}
    for name in a:
        if a[name]["expected"] != "accept":
            continue
        first, second = a[name], b[name]
        deltas = {}
        for stage in STAGES:
            before = accept(first, stage)
            after = accept(second, stage)
            if before != after:
                deltas[stage] = [before, after]
        for mode in MODES:
            def state(row):
                mode_row = row["native"].get(mode)
                if not mode_row:
                    return "not_measured"
                if mode_row["build"]["status"] != "ok":
                    return "link_failed"
                if mode_row["runs"] and all(run["matches_oracle"] for run in mode_row["runs"]):
                    return "oracle_match"
                return "runtime_difference"
            before, after = state(first), state(second)
            if before != after:
                deltas[mode] = [before, after]
        if deltas:
            changes[name] = deltas
    return changes


def main():
    sums = {}
    rows = {}
    for label in sys.argv[1:] or TRACKS:
        sums[label], rows[label] = summary(label, TRACKS[label])
    if {"t1_start", "t1_release"} <= sums.keys():
        sums["t1_changes"] = compare(rows["t1_start"], rows["t1_release"])
    print(json.dumps(sums, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
