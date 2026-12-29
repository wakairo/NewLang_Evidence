#!/usr/bin/env python3
"""Collect elapsed time and Linux peak RSS for one command."""
import argparse
import resource
import subprocess
import time

parser = argparse.ArgumentParser()
parser.add_argument("-v", action="store_true")
parser.add_argument("-o", required=True)
parser.add_argument("command", nargs=argparse.REMAINDER)
args = parser.parse_args()
start = time.monotonic()
completed = subprocess.run(args.command, check=False)
elapsed = time.monotonic() - start
usage = resource.getrusage(resource.RUSAGE_CHILDREN)
with open(args.o, "w") as output:
    output.write(f"Elapsed wall clock (seconds): {elapsed:.4f}\n")
    output.write(f"User CPU (seconds): {usage.ru_utime:.4f}\n")
    output.write(f"System CPU (seconds): {usage.ru_stime:.4f}\n")
    output.write(f"Maximum resident set size (kbytes): {usage.ru_maxrss}\n")
    if completed.returncode < 0:
        output.write(f"Command terminated by signal {-completed.returncode}\n")
raise SystemExit(completed.returncode if completed.returncode >= 0 else 128 - completed.returncode)
