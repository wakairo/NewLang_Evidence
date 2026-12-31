#!/usr/bin/env python3
"""Check the local owner name after the original terminal consumes it."""

import argparse
import csv
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("compiler", type=Path)
    parser.add_argument("trace", type=Path)
    parser.add_argument("driver", type=Path)
    parser.add_argument("fixtures", type=Path)
    args = parser.parse_args()
    diagnostics = {
        "callee-is-owner": "P3-NOT-CALLABLE",
        "duplicate-owner": "P5-DUPLICATE-BINDING",
        "reuse-owner": "P3-USE-AFTER-CONSUME",
        "same-receiver": "P5-DUPLICATE-BINDING",
        "same-scope-callee": "P3-NOT-CALLABLE",
    }
    modes = {"strict": [], "ubsan": ["-fsanitize=undefined", "-fno-sanitize-recover=all"]}
    rows = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    rows.writerow(("source", "phase", "input", "failure", "rc", "observation"))
    sentinel = b"preserve this named output\n"
    with TemporaryDirectory() as directory:
        temp = Path(directory)
        library = temp / "library"
        binary = temp / "native"
        c17 = library.with_suffix(".c")
        header = library.with_suffix(".h")
        for path in sorted(args.fixtures.glob("*.nl")):
            for file in (c17, header):
                file.write_bytes(sentinel)
            diag = diagnostics.get(path.stem)
            for step, command in (("check", ["--check"]),
                                  ("emit", ["--emit-c-library", library])):
                result = subprocess.run([args.compiler, *command, path],
                                        capture_output=True, timeout=30)
                assert result.returncode == (3 if diag else 0), (path, result)
                if diag:
                    assert f"[{diag}]".encode() in result.stderr, (path, result)
                rows.writerow((path.name, step, "", "", result.returncode, diag or ""))
            if diag:
                assert all(file.read_bytes() == sentinel for file in (c17, header))
                continue
            for mode, flags in modes.items():
                subprocess.run(["gcc-14", "-std=c17", "-Wall", "-Wextra",
                                "-Wpedantic", "-Werror", "-O2", *flags, "-I", temp,
                                c17, args.driver, args.trace,
                                "-Wl,--wrap=malloc,--wrap=calloc,--wrap=free",
                                "-o", binary], check=True, timeout=30)
                for i, chosen in (("1", 1), ("7", 2)):
                    for failure in range(3):
                        result = subprocess.run([binary, i],
                                                env=dict(os.environ, P2507_FAIL=str(failure)),
                                                capture_output=True, timeout=30)
                        trace = f"A1:1 A2:1 F{3-chosen} F{chosen} R{0 if failure==chosen else chosen+4}"
                        trace = trace.replace(f"A{failure}:1", f"N{failure}:1")
                        expected = [event for event in trace.split() if event != f"F{failure}"]
                        actual = result.stdout.decode().split()
                        assert result.returncode == 0 and not result.stderr and actual == expected, (
                            path, mode, i, failure, result)
                        rows.writerow((path.name, mode, i, failure, result.returncode, " ".join(actual)))


if __name__ == "__main__":
    main()
