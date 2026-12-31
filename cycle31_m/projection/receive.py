"""Read a pinned projection and check synthetic caller obligations without its builder."""

from hashlib import sha256
import json
from pathlib import Path
import sys


def result_states(summary, mask):
    if summary["encoding"] == "per_exit":
        return summary["exits"][str(mask)]
    states = [
        {"origin": ["actual", slot], "length": ["input_lengths", slot], "ended": []}
        for slot in range(summary["slots"])
    ]
    for action in summary["actions"]:
        condition, slot = action["condition"], action["slot"]
        if mask & (1 << condition):
            current = states[slot]
            states[slot] = {
                "origin": action["origin"],
                "length": action["length"],
                "ended": current["ended"] + [current["origin"]],
            }
    return states


def evaluate(summary, caller, query, states):
    if query["result"] != query["guard"] or query["result"] != query["loan"]:
        return "unknown"
    slot = query["slot"]
    if summary["encoding"] == "lower_bound":
        if query["kind"] == "bounds" and query["index"] < summary["lower_bound"][slot]:
            return "proved"
        return "unknown"
    row = states[slot]
    if query["kind"] == "bounds":
        source, offset = row["length"]
        return "proved" if 0 <= query["index"] < caller[source][offset] else "refuted"
    expected = [query["origin"], query["ended"]]
    return "proved" if expected == [row["origin"], row["ended"]] else "refuted"


def main():
    summary_path, request_path, output = map(Path, sys.argv[1:])
    source = summary_path.read_bytes()
    request = json.loads(request_path.read_text())
    assert sha256(source).hexdigest() == request["artifact_sha256"]
    summary = json.loads(source)
    assert summary["schema"] == "cycle31-relative-owner-experiment-1"
    assert request["fixture"] == summary["fixture"]
    actuals = request["actuals"]
    assert all(value >= summary["minimum_length"]
               for lengths in actuals.values() for value in lengths)
    decisions = []
    for world in request["worlds"]:
        state = None if summary["encoding"] == "lower_bound" else result_states(summary, world["mask"])
        decisions.extend(evaluate(summary, actuals, query, state) for query in world["queries"])
    output.write_text(json.dumps(decisions, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
