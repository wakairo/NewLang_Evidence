#!/usr/bin/env python3
"""Replay the original inline and immediate-binding controls and their exits."""

import argparse
import csv
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory


def expected_trace(name, argument, failure):
    if name.startswith("early-vacant"):
        return ["R8" if argument == "1" else "R0"]
    if name.startswith(("early-loop", "early-program")):
        events = ["A1:1", "F1", "A2:1", "F2"]
        result = None
    elif name.startswith("early-return"):
        events = ["A1:1", "F1"]
        result = 8 if argument == "1" else 0 if failure == 1 else 5
    else:
        events = ["A1:1", "A2:1"]
        if name in ("inline-argument", "adjacent-binding"):
            takes_first = argument == "1"
        else:
            probe_runs = name != "inline-short-left" or argument == "1"
            if probe_runs:
                events.extend(("A3:2x1", "F3"))
            takes_first = failure != 3 and (name == "inline-unary-probe" or argument == "1")
        selected = 1 if takes_first else 2
        events.extend(("F2", "F1") if takes_first else ("F1", "F2"))
        result = 0 if failure == selected else selected + 4
    events = [event.replace(f"A{failure}:", f"N{failure}:") for event in events
              if event != f"F{failure}"]
    if result is not None:
        events.append(f"R{result}")
    return events


def run(argv, **kwargs):
    return subprocess.run(argv, capture_output=True, text=True, timeout=30, **kwargs)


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
            export = "export(c)" in source.read_text()
            command = ["--emit-c-library", library] if export else ["--emit-c17-to", c17]
            outputs = (c17, header) if export else (c17,)
            for file in outputs:
                file.write_bytes(sentinel)
            for kind, operation in (("check", ["--check"]), ("emit", command)):
                result = run([args.compiler, *operation, source])
                code = diagnostics.search(result.stderr)
                rows.writerow((source.name, kind, "", "", result.returncode,
                               code[1] if code else ""))
                if kind == "emit" and result.returncode != 0:
                    assert all(file.read_bytes() == sentinel for file in outputs)
            if result.returncode != 0:
                continue
            stem = source.stem
            for mode, flags in modes.items():
                executable = work / mode
                files = [c17, args.trace]
                if export:
                    files.append(args.fixtures / "driver.c")
                built = run(["gcc-14", "-std=c17", "-Wall", "-Wextra", "-Werror",
                             "-pedantic-errors", *flags, "-I", work, *files,
                             "-Wl,--wrap=malloc,--wrap=calloc,--wrap=free", "-o", executable])
                if built.returncode:
                    sys.stderr.write(built.stderr)
                    raise SystemExit(built.returncode)
                arguments = ("1", "7") if export else ("",)
                if stem.startswith("early-vacant"):
                    failures = range(1)
                elif stem.startswith("early-return"):
                    failures = range(2)
                elif stem in ("inline-argument", "adjacent-binding") or not export:
                    failures = range(3)
                else:
                    failures = range(4)
                for argument in arguments:
                    for failure in failures:
                        command = [executable, argument] if argument else [executable]
                        execution = run(command, env=dict(os.environ, P2507_FAIL=str(failure)))
                        observed = execution.stdout.split()
                        rows.writerow((source.name, mode, argument, failure,
                                       execution.returncode, " ".join(observed)))
                        expected = expected_trace(stem, argument, failure)
                        assert execution.returncode == 0 and not execution.stderr, execution
                        assert observed == expected, (stem, argument, failure, expected, execution)


if __name__ == "__main__":
    main()
