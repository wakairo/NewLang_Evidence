#!/usr/bin/env python3
"""Exercise runtime selection in loop rounds and five separate C ABI choices."""

import argparse
import csv
from itertools import product
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory


def trace(flags, failure, also_result):
    events = []
    for offset, take_first in enumerate(flags):
        first = 2 * offset + 1
        second = first + 1
        for allocation in (first, second):
            events.append(f"{'N' if allocation == failure else 'A'}{allocation}:1")
        order = (second, first) if take_first else (first, second)
        events.extend(f"F{allocation}" for allocation in order if allocation != failure)
    if also_result:
        selected = 2 * len(flags) - int(flags[-1])
        events.append(f"R{0 if selected == failure else 5 if flags[-1] else 6}")
    return events


def run(arguments, **kwargs):
    return subprocess.run(arguments, capture_output=True, text=True, timeout=30, **kwargs)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("compiler", type=Path)
    parser.add_argument("trace", type=Path)
    parser.add_argument("advisor", type=Path)
    parser.add_argument("five", type=Path)
    args = parser.parse_args()
    rows = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    rows.writerow(("source", "phase", "input", "failed_allocation", "rc", "result"))
    modes = {"strict": [], "ubsan": ["-fsanitize=undefined", "-fno-sanitize-recover=all"]}
    loop = args.advisor / "loop-and-mixed-origin" / "own"
    cases = ((loop / "d1_loop_choice_const.nl", (True, True, True, False, False, False)),
             (loop / "d2_loop_choice_j.nl", (False, True, False, False, False, False)),
             (args.five / "five-runtime-selections.nl", None))
    with TemporaryDirectory() as working:
        work = Path(working)
        c17 = work / "five-runtime-selections.c"
        header = c17.with_suffix(".h")
        binary = work / "native"
        for source, loop_flags in cases:
            export = loop_flags is None
            command = (["--emit-c-library", c17.with_suffix("")] if export
                       else ["--emit-c17-to", c17])
            outputs = (c17, header) if export else (c17,)
            for path in outputs:
                path.write_text("preserve this named output")
            for phase, arguments in (("check", ["--check"]), ("emit", command)):
                result = run([args.compiler, *arguments, source])
                code = re.search(r"error\([^)]+\)\[([A-Z0-9-]+)\]", result.stderr)
                rows.writerow((source.name, phase, "", "", result.returncode, code[1] if code else ""))
            if result.returncode:
                assert all(path.read_text() == "preserve this named output" for path in outputs)
                continue
            for mode, flags in modes.items():
                sources = [c17, args.trace] + ([args.five / "driver.c"] if export else [])
                compiled = run(["gcc-14", "-std=c17", "-Wall", "-Wextra", "-Werror",
                                "-pedantic-errors", "-O2", *flags, "-I", work, *sources,
                                "-Wl,--wrap=malloc,--wrap=calloc,--wrap=free", "-o", binary])
                if compiled.returncode:
                    sys.stderr.write(compiled.stderr)
                    raise SystemExit(compiled.returncode)
                choices = (product((True, False), repeat=5) if export else (loop_flags,))
                for option in choices:
                    word = "".join("1" if item else "0" for item in option)
                    parameters = [word] if export else []
                    for failure in range(2 * len(option) + 1):
                        result = run([binary, *parameters],
                                     env=dict(os.environ, P2507_FAIL=str(failure)))
                        expected = trace(option, failure, export)
                        observed = result.stdout.split()
                        assert result.returncode == 0 and not result.stderr and observed == expected, (
                            source, word, failure, expected, result)
                        rows.writerow((source.name, mode, word, failure,
                                       result.returncode, " ".join(observed)))


if __name__ == "__main__":
    main()
