#!/usr/bin/env python3
"""Run both role controls in the ordinary and allocator-failure worlds."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("cc", help="GCC with GNU ld")
args = parser.parse_args()
base = Path(__file__).resolve().parent
build = base / "observed" / "native"
build.mkdir(exist_ok=True)

ptr_cases = [
    "A1:1 A2:1 F1 F2",
    "N1:1",
    "A1:1 N2:1 F1",
]
heap_cases = [
    "A1:4 A2:6 A3:1 F3 A4:1 F4 A5:1 F5 F2 F1",
    "N1:4",
    "A1:4 N2:6 F1",
    "A1:4 A2:6 N3:1 A4:1 F4 A5:1 F5 F1 F2",
    "A1:4 A2:6 A3:1 F3 N4:1 A5:1 F5 F1 F2",
    "A1:4 A2:6 A3:1 F3 A4:1 F4 N5:1 F1 F2",
]
records = []
for name, cases in (("ptr_roles", ptr_cases), ("heap_spare_guarded", heap_cases)):
    source = base / "observed" / "c17" / f"{name}.c"
    generated_sha = hashlib.sha256(source.read_bytes()).hexdigest()
    for optimization in ("-O0", "-O2"):
        binary = build / f"{name}.{optimization[1:]}"
        compile_result = subprocess.run([
            args.cc, "-std=c17", "-pedantic-errors", optimization, str(source),
            str(base / "allocation_trace.c"), "-Wl,--wrap=malloc,--wrap=calloc,--wrap=free",
            "-o", str(binary),
        ], capture_output=True, text=True, timeout=30)
        if compile_result.returncode != 0:
            raise SystemExit(compile_result.stderr)
        for fail_at, events in enumerate(cases):
            result = subprocess.run([str(binary)], capture_output=True, text=True, timeout=10,
                                    env={**os.environ, "PANK_TEST_FAIL_AT": str(fail_at)})
            target = events.split()
            allocations = sum(event.startswith("A") for event in target)
            requests = allocations + sum(event.startswith("N") for event in target)
            target.append(f"TOTAL {requests} {allocations} {allocations}")
            expected_stderr = "\n".join(target) + "\n"
            record = {"case": name, "optimization": optimization, "fail_at": fail_at,
                      "c17_sha256": generated_sha, "exit": result.returncode,
                      "stdout": result.stdout, "stderr": result.stderr,
                      "expected_stderr": expected_stderr}
            records.append(record)
            if (result.returncode, result.stdout, result.stderr) != (0, "", expected_stderr):
                raise SystemExit(json.dumps(record, indent=2))
            print(name, optimization, fail_at, result.stderr.splitlines()[-1])
(base / "observed" / "native.json").write_text(json.dumps(records, indent=2) + "\n")
