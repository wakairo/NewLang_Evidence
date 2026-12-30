#!/usr/bin/env python3
"""Check normal and injected allocation outcomes for the independent controls."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("directory", type=Path, help="an observe.py output directory")
parser.add_argument("cc")
args = parser.parse_args()
directory = args.directory.resolve()
fixture = Path(__file__).resolve().parent / "allocation_trace.c"
checks = json.loads((directory / "checks.json").read_text())["inputs"]
cases = {
    "cases/single-control.pank": ["A1:2 F1", "N1:2"],
    "cases/direct-match.pank": ["A1:2 F1", "N1:2"],
    "cases/withdraw-old.pank": ["A1:2 F1", "N1:2"],
    "cases/unentered-product.pank": ["A1:2 F1", "N1:2"],
    "cases/two-outcomes-replace.pank": [
        "A1:2 A2:2 F1 F2", "N1:2 A2:2 F2", "A1:2 N2:2 F1", "N1:2 N2:2",
    ],
    "cases/runtime-refusal.pank": [
        "A1:1 F1 A2:2 F2", "N1:1 A2:2 F2", "A1:1 F1 N2:2", "N1:1 N2:2",
    ],
    "cases/corrected-check-c17-split.pank": [
        "A1:1 F1 A2:2 A3:2 F2 F3", "N1:1 A2:2 A3:2 F3 F2",
        "A1:1 F1 N2:2", "N1:1 N2:2", "A1:1 F1 A2:2 N3:2 F2", "N1:1 A2:2 N3:2 F2",
        "A1:1 F1 N2:2", "N1:1 N2:2",
    ],
    "legacy/09_open_function.nl": ["A1:1 F1", "N1:1"],
}
native = directory / "native"
native.mkdir(exist_ok=True)
records = []
for path, expected_masks in cases.items():
    result = checks[path]
    if result["check"]["exit"] != 0 or result["c17"]["exit"] != 0:
        continue
    source = directory / Path(path).with_suffix(".c")
    assert hashlib.sha256(source.read_bytes()).hexdigest() == result["c17"]["sha256"]
    for opt in ("-O0", "-O2"):
        executable = native / (source.stem + "." + opt[1:])
        command = [args.cc, "-std=c17", "-pedantic-errors", opt, str(source), str(fixture),
                   "-Wl,--wrap=malloc,--wrap=calloc,--wrap=free", "-o", str(executable)]
        subprocess.run(command, capture_output=True, encoding="utf-8", check=True, timeout=20)
        for mask, want in enumerate(expected_masks):
            run = subprocess.run([str(executable)], capture_output=True, encoding="utf-8",
                                 env={**os.environ, "PANK_TEST_FAILURE_MASK": str(mask)}, timeout=10)
            events = want.split()
            allocated = sum(event.startswith("A") for event in events)
            attempts = allocated + sum(event.startswith("N") for event in events)
            stderr = "\n".join(events + [f"TOTAL {attempts} {allocated} {allocated}"]) + "\n"
            observed = {"source": path, "optimization": opt, "failure_mask": mask,
                        "exit": run.returncode, "stdout": run.stdout, "stderr": run.stderr,
                        "expected_stderr": stderr}
            records.append(observed)
            if (run.returncode, run.stdout, run.stderr) != (0, "", stderr):
                raise SystemExit(json.dumps(observed, indent=2))
(directory / "native.json").write_text(json.dumps(records, indent=2) + "\n")
print(f"{len(records)} native observations matched")
