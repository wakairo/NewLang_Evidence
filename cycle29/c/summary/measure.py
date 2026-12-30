#!/usr/bin/env python3
from hashlib import sha256
from pathlib import Path
import statistics
import subprocess
import sys
import time

compiler = str(Path(sys.argv[1]).resolve())
record = Path("results/grow.json")
pin = sha256(record.read_bytes()).hexdigest()
paths = {
    "normal_body_CHECK": [compiler, "--check", "inputs/sum.nl"],
    "standalone_profile_CHECK": [sys.executable, "subset-summary.py", "check", str(record), pin, "inputs/sum.client"],
}

def measured(argv):
    runs = []
    for _ in range(9):
        start = time.perf_counter_ns()
        subprocess.run(argv, check=True, capture_output=True)
        runs.append((time.perf_counter_ns() - start) / 1_000_000)
    return runs

print("summary_bytes", record.stat().st_size, sep="\t")
for mode, argv in paths.items():
    ms = measured(argv)
    print(mode, len(ms), f"{statistics.median(ms):.3f}", ",".join(f"{x:.3f}" for x in ms), sep="\t")
