#!/usr/bin/env python3
"""Check just the lab's direct, disjoint field effects from serialized data."""
import json
import sys
from pathlib import Path


def decide(record, query):
    if not record["collected"] or not record["effects_known"] or not record["returns"]:
        return "unavailable"
    actuals = query["actuals"]
    for premise in record["premises"]:
        if set(premise) == {"live to write"}:
            argument = actuals[premise["live to write"]]
            if not argument["live"] or not argument["writable"]:
                return "precondition_rejected"
        elif set(premise) == {"apart"}:
            left, right = (actuals[formal]["root"] for formal in premise["apart"])
            if left == right:
                return "precondition_rejected"
        else:
            return "unsupported_premise"
    writes = set()
    for effect in record["effects"]:
        if (set(effect) != {"kind", "parameter", "place"} or effect["kind"] != "Change"
                or not effect["place"].isidentifier()):
            return "unsupported_effect"
        writes.add((actuals[effect["parameter"]]["root"], effect["place"]))
    if query["kind"] == "known_value":
        return "post_value_not_serialized"
    if query["kind"] != "unchanged":
        return "unsupported_postcondition"
    target = tuple(query["location"])
    if target[1] not in query["fields"].get(target[0], []):
        return "unsupported_target"
    return "may_change" if target in writes else "frame_verified_in_lab"


report, queries = (json.loads(Path(name).read_text()) for name in sys.argv[1:])
for query in queries:
    try:
        observed = decide(report, query)
    except (KeyError, TypeError, ValueError):
        observed = "unknown"
    print(query["name"], observed, sep="\t")
    if observed != query["expected"]:
        raise SystemExit(1)
