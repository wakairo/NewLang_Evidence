#!/usr/bin/env python3
"""Measure detached encodings of four finite, synthetic proof obligations."""

import argparse
import csv
import itertools
import json
import statistics
import sys
import time


def source_outcome(case, state):
    """The source-level reference; it is kept outside the summary payload."""
    if case == "nested":
        for index, enabled in enumerate(state):
            if not enabled:
                return ("formal", "closed-prefix", index)
        return (f"fresh-{len(state)}", "closed-prefix", len(state))
    if case == "dependent":
        left, right = "actual-a", "actual-b"
        for index, enabled in enumerate(state):
            use = enabled if index % 2 == 0 else not enabled
            if use and left == ("actual-a" if index % 3 else "actual-b"):
                left, right = right, left
        return (left, right, int(left == "actual-b"))
    if case == "loop-local":
        terminal = 0
        for enabled in state:
            made = 2 if enabled else 1
            terminal += made
        return ("actual-a", "closed", terminal)
    before, after = state[0], state[1]
    return ("actual-a" if before else "actual-b",
            "actual-c" if after else "actual-d", int(before != after))


def certificate(case, width):
    if case == "nested":
        return {"shape": "choice", "branches": [
            [index, "formal", "closed-prefix", index] for index in range(width)
        ], "otherwise": [f"fresh-{width}", "closed-prefix", width]}
    if case == "dependent":
        return {"shape": "exchange", "premise": "different actuals",
                "entry": ["actual-a", "actual-b"],
                "steps": [[index, index % 2 == 0, "actual-a" if index % 3 else "actual-b"]
                          for index in range(width)]}
    if case == "loop-local":
        return {"shape": "repeat-local", "iterations": width,
                "hold": "actual-a", "finish_on_true": 2, "finish_on_false": 1}
    return {"shape": "read-epochs",
            "entry": ["actual-a", "actual-b"],
            "exit": ["actual-c", "actual-d"],
            "observations": [0, 1], "effect": "external write to guard place"}


def apply_certificate(encoded, state):
    shape = encoded["shape"]
    if shape == "choice":
        for event, origin, finish, count in encoded["branches"]:
            if not state[event]:
                return (origin, finish, count)
        return tuple(encoded["otherwise"])
    if shape == "exchange":
        first, second = encoded["entry"]
        for event, expected, original in encoded["steps"]:
            if state[event] == expected and first == original:
                first, second = second, first
        return (first, second, int(first != encoded["entry"][0]))
    if shape == "repeat-local":
        assert len(state) == encoded["iterations"]
        return (encoded["hold"], "closed",
                sum(encoded["finish_on_true"] if present else encoded["finish_on_false"]
                    for present in state))
    before, after = (state[event] for event in encoded["observations"])
    return (encoded["entry"][0 if before else 1],
            encoded["exit"][0 if after else 1], int(before != after))


def measure(encoding, checker, inputs, expected, repeats):
    payload = json.dumps(encoding, separators=(",", ":")).encode()
    durations = []
    for _ in range(repeats):
        start = time.perf_counter_ns()
        decoded = json.loads(payload)
        results = [checker(decoded, case) for case in inputs]
        durations.append(time.perf_counter_ns() - start)
    differences = sum(result != want for result, want in zip(results, expected))
    return len(payload), round(statistics.median(durations) / 1000, 1), differences


def key(state):
    return "".join("1" if flag else "0" for flag in state)


def lookup(table, inputs):
    return tuple(table[key(inputs)])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeats", type=int, default=30)
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    writer.writerow(("workload", "bits", "encoding", "states", "bytes",
                     "median_decode_verify_us", "different"))
    for case in ("nested", "dependent", "loop-local", "extern-write"):
        for width in ((2,) if case == "extern-write" else (2, 4, 8)):
            inputs = list(itertools.product((False, True), repeat=width))
            outcomes = [source_outcome(case, state) for state in inputs]
            table = dict(zip(map(key, inputs), outcomes))
            guarded = certificate(case, width)
            encodings = [("table", table, lookup), ("guarded", guarded, apply_certificate)]
            if case == "extern-write":
                same_epoch = guarded | {"observations": [0, 0]}
                encodings.append(("unsound-always-same-epoch", same_epoch, apply_certificate))
            for name, encoded, checker in encodings:
                metrics = measure(encoded, checker, inputs, outcomes, args.repeats)
                assert metrics[2] == (2 if name.startswith("unsound") else 0), (case, name, metrics)
                writer.writerow((case, width, name, len(inputs), *metrics))


if __name__ == "__main__":
    main()
