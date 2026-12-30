"""Compile and assess a checkpoint edit using the public or sealed test cases."""
import argparse
from collections import Counter
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
import checkpoint_oracle as oracle

FIXTURE = oracle.HISTORY.parent / "change-authoring"
sys.path.insert(0, str(FIXTURE))
spec = importlib.util.spec_from_file_location("checkpoint_build_phases", FIXTURE / "machine.py")
engine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(engine)
engine.ENVIRONMENT = {
    "PATH": "/usr/local/bin:/usr/bin:/bin",
    "LC_ALL": "C",
    "ASAN_OPTIONS": "detect_leaks=1:halt_on_error=1",
    "UBSAN_OPTIONS": "halt_on_error=1",
}


def compare_one(executable, commands, initial, fault):
    stdout, stderr, code, problem = engine.run(
        [executable, str(fault), commands.hex(), initial.hex()], 10
    )
    status, output, heap = oracle.expected(commands, initial, fault)
    required = {"status": status, "results": output.hex(), "allocations": oracle.base.trace_steps(heap.trace)}
    if problem or code != 0:
        reason = problem or ("sanitizer" if "Sanitizer" in stderr or "runtime error:" in stderr else "driver_failed")
        return [reason], required, {"return_code": code, "diagnostic": stderr[:1200]}
    try:
        actual = json.loads(stdout)
        if not isinstance(actual, dict) or not engine.DRIVER_FIELDS <= actual.keys():
            raise ValueError("Incomplete driver result")
        trace = oracle.base.trace_steps(actual["trace"])
    except (ValueError, TypeError, AssertionError, KeyError):
        return ["invalid_driver_report"], required, {}
    issues = []
    if actual["status"] != status or actual["results"] != output.hex():
        issues.append("external_result")
    if trace != required["allocations"]:
        issues.append("ownership_trace")
    if not actual["input_matches"] or not actual["guards_match"] or actual["outstanding"]:
        issues.append("input_guard_or_unreleased_allocation")
    return issues, required, {
        "status": actual["status"], "results": actual["results"], "allocations": trace,
        "input_matches": actual["input_matches"], "guards_match": actual["guards_match"],
        "outstanding": actual["outstanding"],
    }


def first_difference(required, actual):
    if "results" not in actual:
        return {}
    expected, received = required["results"], actual["results"]
    offset = next((i for i in range(0, min(len(expected), len(received)), 2)
                   if expected[i:i + 2] != received[i:i + 2]), None)
    if offset is None:
        return {"outer_status_expected": required["status"], "outer_status_actual": actual["status"],
                "expected_output_bytes": len(expected) // 2, "actual_output_bytes": len(received) // 2}
    start = offset // 32 * 32
    return {"frame": offset // 32, "expected_frame": expected[start:start + 32],
            "actual_frame": received[start:start + 32]}


def observe(executable, cases, detailed):
    failures, groups = Counter(), Counter()
    mismatches = []
    fingerprint = sha256()
    count = matched = 0
    for name, commands, initial, fault in oracle.trials(cases):
        count += 1
        labels, expected, actual = compare_one(executable, commands, initial, fault)
        fingerprint.update(json.dumps(actual, sort_keys=True, separators=(",", ":")).encode())
        if not labels:
            matched += 1
            continue
        failures.update(labels)
        if name not in groups and len(mismatches) < 3 and detailed:
            record = {"case": name, "failure": labels, "allocation_fault": fault,
                      "input_frames": [commands[i:i + 16].hex() for i in range(0, len(commands), 16)],
                      "initial_output_size": len(initial),
                      "first_difference": first_difference(expected, actual)}
            if "ownership_trace" in labels:
                paired = zip(expected["allocations"], actual["allocations"])
                record["first_ownership_difference"] = next(
                    ({"expected": want, "actual": got} for want, got in paired if want != got),
                    {"expected_steps": len(expected["allocations"]), "actual_steps": len(actual["allocations"])},
                )
            if "diagnostic" in actual:
                record["diagnostic"] = actual["diagnostic"]
            mismatches.append(record)
        groups[name] += 1
    result = {"observations": count, "matched": matched, "differences_by_observation": dict(failures),
              "failed_scenario_groups": dict(groups), "observable_fingerprint": fingerprint.hexdigest()}
    return result, mismatches


def read_holdout(path):
    payload = path.read_bytes()
    seal = (Path(__file__).resolve().parent / "HOLDOUT.sha256").read_text().strip()
    if sha256(payload).hexdigest() != seal:
        raise ValueError("The holdout suite differs from its published SHA-256.")
    cases = [(row["id"], bytes.fromhex(row["frames"]), row["capacity"]) for row in json.loads(payload)]
    if len({name for name, _, _ in cases}) != len(cases):
        raise ValueError("Holdout case identifiers must be unique.")
    return cases


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("language", choices=("c", "pank"))
    p.add_argument("out", type=Path)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--partition", choices=("feedback", "holdout"), required=True)
    p.add_argument("--holdout-suite", type=Path)
    p.add_argument("--compiler", type=Path)
    args = p.parse_args()
    if args.language == "pank" and not args.compiler:
        p.error("Pank requires --compiler.")
    if (args.partition == "holdout") != (args.holdout_suite is not None):
        p.error("Supply --holdout-suite for the holdout partition only.")
    detailed = args.partition == "feedback"
    cases = list(oracle.feedback_cases()) if detailed else read_holdout(args.holdout_suite)
    feedback = []

    def assess(executable, _):
        result, entries = observe(executable, cases, detailed)
        for entry in entries:
            if len(feedback) < 3 and all(prior["case"] != entry["case"] for prior in feedback):
                feedback.append(entry)
        return result

    engine.compare = assess
    candidate = args.candidate.read_bytes()
    out = args.out.resolve()
    compiler = args.compiler.resolve() if args.compiler else None
    result = engine.evaluate(candidate, out, args.language, 16, compiler)
    result.pop("baseline_sha256")
    result.pop("level")
    result["partition"] = args.partition
    (out / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    if detailed:
        phase = result["machine_stopped_at"]
        log = out / f"{phase}.log"
        diagnosis = log.read_text(errors="replace")[:5000] if phase and log.is_file() else ""
        (out / "feedback.json").write_text(json.dumps({
            "passed": result["passed"], "machine_stopped_at": phase,
            "diagnostic": diagnosis, "failures": feedback,
        }, indent=2) + "\n")
    print(json.dumps({"partition": args.partition, "language": args.language, "passed": result["passed"],
                      "machine_stopped_at": result["machine_stopped_at"],
                      "counts": {phase: (data["matched"], data["observations"])
                                 for phase, data in result["phases"].items() if phase.endswith("-observations")}}))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
