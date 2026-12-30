"""Check a locally built reference executable against the command-state oracle."""

import argparse
import json
from pathlib import Path
import subprocess

from oracle import STAGES, assert_trace, cases, expected, fault_positions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=STAGES)
    parser.add_argument("executable", type=Path)
    args = parser.parse_args()
    fixtures = list(cases(args.phase))
    trials = 0
    for case in fixtures:
        for failure in fault_positions(args.phase, case):
            truth = expected(args.phase, case, failure)
            run = subprocess.run(
                [str(args.executable.resolve()), str(failure),
                 case.commands.hex(), case.initial_output.hex()],
                capture_output=True, text=True, check=True, timeout=8,
            )
            try:
                observed = json.loads(run.stdout)
                actual = (observed["status"], observed["results"], observed["input_matches"],
                          observed["guards_match"], observed["outstanding"])
                wanted = (truth.status, truth.results.hex(), True, True, 0)
                if actual != wanted:
                    raise AssertionError(f"expected {wanted}, got {actual}")
                assert_trace(truth.trace, observed["trace"])
            except (AssertionError, KeyError, ValueError) as exc:
                raise SystemExit(f"{case.name}, allocation failure {failure}: {exc}") from exc
            trials += 1
    print(f"{args.phase}: {len(fixtures)} sequences, {trials} executions passed")


if __name__ == "__main__":
    main()
