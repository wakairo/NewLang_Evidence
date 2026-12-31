"""Recheck the final-operation attribution in pilot case 1c.5, using frozen C sources."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import grade
from oracle import Kind, Op

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("raw", type=Path, help="Verified, extracted pilot archive root")
parser.add_argument("output", type=Path, help="New directory for raw diagnostic logs")
parser.add_argument("image", help="Local OCI worker image")
args = parser.parse_args()
args.output.mkdir()
run = args.raw / "run"
original = grade.load_cases
stage_reports = json.loads((run / "report.json").read_text())["stages"]
summary = []
for stage in (stage for stage in stage_reports if stage["arm"] == "c"):
    phase = stage["phase"]
    digest = stage["snapshot"]["candidate_sha256"]
    candidate = args.output / f"phase-{phase}-candidate.c"
    candidate.write_bytes((run / "objects" / digest).read_bytes())
    assert hashlib.sha256(candidate.read_bytes()).hexdigest() == digest

    cases = []
    for partition in ("public", "sealed"):
        seed = run / "seeds" / f"{partition}.txt"
        baseline = next(case for case in original(phase, seed) if case["id"] == "1c.5")
        baseline["needs"] = []
        baseline["id"] = f"{partition}-terminal"
        witness = copy.deepcopy(baseline)
        witness["id"] = f"{partition}-state-after"
        witness["words"][0] += 1
        witness["words"].extend([int(Op.STATE), 0, 0, 0, 0, 0])
        witness["expect"].append([int(Kind.OK), 1, 1, 0])
        cases.extend((baseline, witness))

    grade.load_cases = lambda _phase, _seed: cases
    output = args.output / f"phase-{phase}"
    grade.grade(SimpleNamespace(
        candidate=candidate, output=output, language="c", phase=phase,
        seed_file=args.raw / "run" / "seeds" / "public.txt", public_examples=None,
        image=args.image, cc="gcc-14", pank_compiler="newlangc",
        build_timeout=60, case_timeout=15,
    ))
    result = json.loads((output / "report.json").read_text())
    for case in result["checks"]:
        case_path = output / "cases" / case["id"]
        normal_events, violations = grade.observed_events(case_path / "normal.stderr")
        assert not violations, violations
        summary.append({
            "phase": phase, "source_sha256": digest, "case": case["id"],
            "modes": {mode: {
                "status": value["status"],
                "monitor_failures": value.get("monitor_failures", []),
            } for mode, value in case["runs"].items()},
            "normal_frees": [event for event in normal_events["alloc"]
                             if event["action"] == "free"],
        })

print(json.dumps(summary, indent=2))
