#!/usr/bin/env python3
"""Time the existing frozen-cohort runner without changing its result columns."""

import csv
import json
from pathlib import Path
import runpy
import statistics
import sys
from time import perf_counter_ns


def main():
    runner_path, *runner_args = sys.argv[1:]
    runner = runpy.run_path(runner_path)["main"]
    runner_globals = runner.__globals__
    invoke = runner_globals["invoke"]
    timings = {}

    def timed_invoke(stage, arguments, timeout, run, seed, result, environment):
        start = perf_counter_ns()
        outcome = invoke(stage, arguments, timeout, run, seed, result, environment)
        timings[(seed, stage)] = perf_counter_ns() - start
        return outcome

    runner_globals["invoke"] = timed_invoke
    sys.argv = [runner_path, *runner_args]
    start = perf_counter_ns()
    runner()
    elapsed_ns = perf_counter_ns() - start
    output = Path(runner_args[2])
    with (output / "process-times-ns.tsv").open("x", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(("seed", "stage", "elapsed_ns"))
        for (seed, stage), elapsed in sorted(timings.items()):
            writer.writerow((seed, stage, elapsed))
    summary = {"elapsed_ns": elapsed_ns, "stages": {}}
    for stage in runner_globals["STAGES"]:
        samples = [elapsed for (_, phase), elapsed in timings.items() if phase == stage]
        if samples:
            summary["stages"][stage] = {
                "calls": len(samples),
                "median_ns": statistics.median(samples),
                "total_ns": sum(samples),
            }
    (output / "process-time-summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
