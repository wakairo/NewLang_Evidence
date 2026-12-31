#!/usr/bin/env python3
"""Check the public inline-parent and adjacent-binding continuation controls."""

import argparse
import csv
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory


def run(argv, **kwargs):
    return subprocess.run(argv, capture_output=True, text=True, **kwargs)


def expected_trace(name, condition, failure):
    if name == "inline-argument":
        takes_first = condition == "1"
        events = ["A1:1", "A2:1"]
    else:
        takes_first = failure != 3
        events = ["A1:1", "A2:1", "A3:2x1", "F3"]
    selected = 1 if takes_first else 2
    events.extend(("F2", "F1") if takes_first else ("F1", "F2"))
    events = [event.replace(f"A{failure}:", f"N{failure}:") for event in events
              if event != f"F{failure}"]
    events.append(f"R{0 if failure == selected else selected + 4}")
    return events


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("compiler", type=Path)
    parser.add_argument("trace", type=Path)
    parser.add_argument("fixtures", type=Path)
    args = parser.parse_args()
    rows = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    rows.writerow(("source", "mode", "input", "failure", "rc", "observation"))
    diagnostics = re.compile(r"error\([^)]+\)\[([A-Z0-9-]+)\]")
    modes = {"strict": [], "ubsan": ["-fsanitize=undefined", "-fno-sanitize-recover=all"]}
    with TemporaryDirectory() as temporary:
        work = Path(temporary)
        library = work / "library"
        c17 = library.with_suffix(".c")
        header = library.with_suffix(".h")
        sentinel = b"keep this named output\n"
        for source in sorted(args.fixtures.glob("*.nl")):
            for file in (c17, header):
                file.write_bytes(sentinel)
            for kind, operation in (("check", ["--check"]),
                                    ("library", ["--emit-c-library", library])):
                result = run([args.compiler, *operation, source])
                code = diagnostics.search(result.stderr)
                rows.writerow((source.name, kind, "", "", result.returncode,
                               code[1] if code else ""))
                if kind == "library" and result.returncode == 0:
                    break
                if kind == "library" and result.returncode != 0:
                    assert all(file.read_bytes() == sentinel for file in (c17, header))
            if result.returncode != 0:
                continue
            for mode, flags in modes.items():
                executable = work / mode
                build = run(["gcc-14", "-std=c17", "-Wall", "-Wextra", "-Werror",
                             "-pedantic-errors", *flags, "-I", work, c17,
                             args.fixtures / "driver.c", args.trace,
                             "-Wl,--wrap=malloc,--wrap=calloc,--wrap=free", "-o", executable])
                if build.returncode:
                    sys.stderr.write(build.stderr)
                    raise SystemExit(build.returncode)
                for condition in ("1", "7"):
                    count = 4 if source.stem == "inline-unary-probe" else 3
                    for failure in range(count):
                        execution = run([executable, condition],
                                        env=dict(os.environ, P2507_FAIL=str(failure)))
                        observed = execution.stdout.split()
                        rows.writerow((source.name, mode, condition, failure,
                                       execution.returncode, " ".join(observed)))
                        assert execution.returncode == 0 and not execution.stderr, execution
                        assert observed == expected_trace(source.stem, condition, failure), execution


if __name__ == "__main__":
    main()
