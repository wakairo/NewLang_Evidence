"""Serialize the independently verified fixture's relative facts.

The examples are handwritten observations of one contract. This utility is
neither an extractor from arbitrary Pank code nor a proof checker.
"""
from hashlib import sha256
import json
from pathlib import Path
import sys

ABI = "heap-u8-grow-3-tags"
SCHEMA = "pank-closed-summary-demo-1"

def make_summary(body_sha, owner_count, arm_count):
    tags = ["More", "Same", "Enough"] + [f"Case{i}" for i in range(3, arm_count)]
    owners = list(range(owner_count))
    arms = {}
    for number, tag in enumerate(tags):
        rows = []
        for owner in owners:
            fresh = number == 0 or (number >= 3 and (number + owner) % 2 == 0)
            rows.append({
                "slot": owner,
                "origin": "fresh" if fresh else "actual",
                "length": "want" if fresh else "input_length",
                "old_ended": fresh,
            })
        transition = ("grow", "try_failed", "no_attempt")[number] if number < 3 else "synthetic"
        arms[tag] = {"transition": transition, "owners": rows}
    return {
        "schema": SCHEMA,
        "abi": ABI,
        "body_sha256": body_sha,
        "precondition": "distinct_alive_input_owners_and_no_conflicting_loans",
        "body_kind": "checked_fixture" if (owner_count, arm_count) == (1, 3) else "synthetic_shape",
        "effects_complete": True,
        "slots": owners,
        "cases": arms,
    }

def save_summary(path, summary):
    data = json.dumps(summary, separators=(",", ":"), sort_keys=True).encode("utf-8") + b"\n"
    path.write_bytes(data)
    return sha256(data).hexdigest()

def main():
    body, output, owners, conditions = sys.argv[1:]
    body_sha = sha256(Path(body).read_bytes()).hexdigest()
    summary = make_summary(body_sha, int(owners), int(conditions))
    parent = Path(output)
    digest = save_summary(parent, summary)
    print(json.dumps({"body_sha256": body_sha, "abi": ABI, "artifact_sha256": digest}))

if __name__ == "__main__":
    main()
