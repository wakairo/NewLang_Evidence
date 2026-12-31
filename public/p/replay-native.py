"""Replay the five public producer cases with strict C17 and UBSan."""

import argparse
import csv
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("compiler", type=Path)
    parser.add_argument("probes", type=Path,
                        help="advisor directory compiler-e3295614")
    parser.add_argument("trace", type=Path,
                        help="tests/p2507/trace.c from the compiler checkout")
    args = parser.parse_args()

    modes = {"strict": [], "ubsan": ["-fsanitize=undefined", "-fno-sanitize-recover=all"]}
    cases = ("e1_mixed_tail", "e2_mixed_let", "e5_mixed_via_helper",
             "e7_replace_unconditional", "e8_mixed_main_inline")
    paths = args.probes / "loop-and-mixed-origin" / "own"
    import sys
    rows = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    rows.writerow(("source", "mode", "failed_allocation", "observed"))
    with TemporaryDirectory() as temporary:
        work = Path(temporary)
        for case in cases:
            source = paths / f"{case}.nl"
            c17 = work / f"{case}.c"
            subprocess.run([args.compiler, "--check", source], check=True)
            subprocess.run([args.compiler, "--emit-c17-to", c17, source], check=True)
            normal = ("A1:1 F1 A2:1 F2 A3:1 F3 A4:1 F4" if case == cases[3]
                      else "A1:1 A2:1 F2 F1 A3:1 A4:1 F3 F4")
            for mode, flags in modes.items():
                executable = work / f"{case}-{mode}"
                subprocess.run(["gcc-14", "-std=c17", "-Wall", "-Wextra",
                                "-Wpedantic", "-Werror", "-O2", *flags, c17,
                                args.trace, "-Wl,--wrap=malloc,--wrap=calloc,--wrap=free",
                                "-o", executable], check=True)
                for failure in range(5):
                    result = subprocess.run(
                        [executable], env=dict(os.environ, P2507_FAIL=str(failure)),
                        check=True, capture_output=True, text=True)
                    failed = f"F{failure}"
                    expected = normal.replace(f"A{failure}:1", f"N{failure}:1")
                    expected = [event for event in expected.split() if event != failed]
                    observed = result.stdout.split()
                    if result.stderr or expected != observed:
                        raise SystemExit(f"{case} {mode} {failure}: {expected}, {result}")
                    rows.writerow((source.name, mode, failure, " ".join(observed)))


if __name__ == "__main__":
    main()
