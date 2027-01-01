import argparse
from collections import Counter
import json
from pathlib import Path
import re

EXPECTED_CODES = {
    "arm-owner-leak": {"P6-AVAILABILITY-JOIN", "P5-SCOPE-OBLIGATION"},
    "winner-leak": {"P5-SCOPE-OBLIGATION"},
    "winner-consumed-twice": {"P3-USE-AFTER-CONSUME"},
    "loser-use-after-consume": {"P3-USE-AFTER-CONSUME"},
    "stale-root-read": {"P3-STALE-POINTER"},
    "wrong-domain-end": {"P3-DOMAIN-MISMATCH"},
    "oom-owner-leak": {"P5-SCOPE-OBLIGATION"},
    "wrong-backing-free": {"P4-ALLOCATION-MISMATCH"},
    "post-release-loan": {"P3-USE-AFTER-CONSUME"},
}
MODES = ("native", "asan", "ubsan")

def diagnostics(path, case, mode):
    directory = path / "cases" / case
    text = (directory / (mode + ".stderr")).read_text(errors="replace")
    return re.findall(r"error\([^)]*\)\[([A-Z0-9-]+)\]", text)

def summarize(path):
    data = json.loads((path / "results.json").read_text())
    verdicts = {}
    counts = {"ptr": Counter(), "heap": Counter()}
    for result in data["results"]:
        case = result["case"]
        kind = case.rsplit("-", 1)[-1]
        summary = counts[kind]
        codes = {phase: diagnostics(path, case, phase) for phase in ("check", "emit")}
        record = {phase: {"status": result[phase]["status"], "codes": code}
                  for phase, code in codes.items()}
        verdicts[case] = record
        if case.startswith("N"):
            summary["negative"] += 1
            record["expected_reason"] = result["expected_reason"]
            expected = EXPECTED_CODES[result["expected_reason"]]
            for phase, code in codes.items():
                status = result[phase]["status"]
                if status == 0:
                    summary[f"negative_{phase}_incorrect_acceptance"] += 1
                elif isinstance(status, int) and status > 0 and any(x in expected for x in code):
                    summary[f"negative_{phase}_intended_rejection"] += 1
                else:
                    summary[f"negative_{phase}_other"] += 1
            for file_flag in ("sentinel_preserved", "header_sentinel_preserved"):
                record[file_flag] = result[file_flag]
                summary[f"negative_{file_flag}"] += result[file_flag]
            continue
        summary["positive"] += 1
        for phase in ("check", "emit"):
            summary[f"positive_{phase}_accepted"] += result[phase]["status"] == 0
        for mode in MODES:
            measured = result.get("execution", {}).get(mode)
            if not measured:
                record[mode] = {"status": "not reached"}
                continue
            linked = measured["build"]["status"] == 0
            measured_runs = measured["runs"]
            passed = sum(run["passes"] for run in measured_runs)
            record[mode] = {
                "linked": linked, "runs": len(measured_runs), "passed": passed,
                "oom_runs": sum(run["expected"]["fail_at"] > 0 for run in measured_runs),
                "failed_indexes": [index for index, run in enumerate(measured_runs) if not run["passes"]],
            }
            summary[f"{mode}_linked"] += linked
            summary[f"{mode}_runs"] += len(measured_runs)
            summary[f"{mode}_passed"] += passed
            summary[f"{mode}_oom_runs"] += record[mode]["oom_runs"]
    return {"archive_sha256": data["archive_sha256"], "counts": counts, "cases": verdicts}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", type=Path, nargs="+")
    args = parser.parse_args()
    results = {str(path): summarize(path) for path in args.paths}
    print(json.dumps(results, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
