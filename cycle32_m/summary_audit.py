#!/usr/bin/env python3
"""Time the production check and summary audit for fixed public inputs."""

import argparse
import csv
import hashlib
import json
import statistics
import subprocess
import sys
import time
from pathlib import Path


def measured(command, repeats):
    durations = []
    for _ in range(repeats):
        started = time.perf_counter_ns()
        process = subprocess.run(command, capture_output=True, timeout=20)
        durations.append(time.perf_counter_ns() - started)
    return process.returncode, process.stdout, round(statistics.median(durations) / 1000)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("binary", type=Path)
    parser.add_argument("compiler", type=Path)
    parser.add_argument("advisor", type=Path)
    parser.add_argument("--repeats", type=int, default=7)
    args = parser.parse_args()
    pinned = args.compiler / "tests/p2596/owner-result-cases"
    cases = (
        ("nested", args.advisor / "known-condition/own/b05_nested_three_deep.nl",
         ("open_letter", "close_letter")),
        ("nested-heap", args.advisor / "known-condition/heap/b05_nested_three_deep.nl",
         ("open_letter", "close_letter")),
        ("two-pairs", args.advisor / "known-condition/own/b04_two_independent_pairs.nl",
         ("open_letter", "close_letter")),
        ("loop-local", args.advisor / "choice-called-from-loop/own/s2_loop_const_actuals.nl",
         ("step", "open_letter", "close_letter")),
        ("loop-local-heap", args.advisor / "choice-called-from-loop/heap/s2_loop_const_actuals.nl",
         ("step", "open_letter", "close_letter")),
        ("delivery", pinned / "delivery.nl", ("decide", "relay", "finish")),
        ("exchange", pinned / "exchange.nl", ("replace_owner", "forward")),
        ("mixed", pinned / "mixed.nl", ("make",)),
        ("transfer", pinned / "transfer.nl", ("route", "forwarded")),
        ("external", pinned / "foreign.nl", ("one", "forward", "next_id", "observed")),
    )
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    writer.writerow(("workload", "input_sha256", "check_status", "check_us",
                     "audit_status", "audit_us", "target_definitions",
                     "target_definition_bytes", "target_calls", "target_answered",
                     "all_calls", "all_compared", "all_answered", "all_wrong", "all_open"))
    for label, source, scope in cases:
        check, _, check_time = measured([args.binary, "--check", source], args.repeats)
        audited, lines, audit_time = measured([args.binary, "--audit-summaries", source], args.repeats)
        records = [(record, json.loads(record)) for record in lines.splitlines()]
        definitions = [line for line, parsed in records if parsed.get("function") in scope]
        calls = [parsed for _, parsed in records if parsed.get("call") in scope]
        totals = [parsed for _, parsed in records if "calls" in parsed][-1]
        writer.writerow((label, hashlib.sha256(source.read_bytes()).hexdigest(),
                         check, check_time, audited, audit_time, len(definitions),
                         sum(len(line) + 1 for line in definitions), len(calls),
                         sum(call["answered"] for call in calls), totals["calls"],
                         totals["compared"], totals["answered"], sum(totals["wrong"].values()),
                         sum(totals["open"].values())))


if __name__ == "__main__":
    main()
