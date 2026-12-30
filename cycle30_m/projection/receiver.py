"""Check one supplied caller-state query without loading a callee body.

The pin represents externally checked evidence. A matching digest by itself
does not prove that arbitrary data describes a compiler or producer correctly.
"""
from hashlib import sha256
import json
from pathlib import Path
import sys

ABI = "heap-u8-grow-3-tags"
SCHEMA = "pank-closed-summary-demo-1"
PRECONDITION = "distinct_alive_input_owners_and_no_conflicting_loans"
TRANSITIONS = {"More": "grow", "Same": "try_failed", "Enough": "no_attempt"}

def evaluate(summary, caller):
    if summary.get("body_kind") != "checked_fixture":
        return "invalid", "synthetic_shape"
    if summary.get("precondition") != PRECONDITION or not caller["precondition_met"]:
        return "unknown", "entry_precondition"
    if summary.get("effects_complete") is not True:
        return "unknown", "missing_effect_information"
    if set(summary.get("cases", {})) != set(TRANSITIONS) or summary.get("slots") != [0]:
        return "unknown", "incomplete_exit_partition"
    if caller["tag_occurrence"] != caller["returned_occurrence"]:
        return "unknown", "tag_occurrence_does_not_match"
    if caller["owner_occurrence"] != caller["returned_occurrence"]:
        return "unknown", "owner_occurrence_does_not_match"
    if caller["live_loan"] is not True:
        return "unknown", "missing_live_loan"
    if caller["active_loan"] != caller["scope"]:
        return "unknown", "different_loan_scope"
    if caller["loan_generation"] != caller["result_generation"]:
        return "unknown", "stale_owner_generation"

    tag = caller["tag"]
    case = summary["cases"].get(tag)
    if case is None:
        return "unknown", "unproved_tag"
    shape = ("fresh", "want", True) if tag == "More" else ("actual", "input_length", False)
    rows = case.get("owners", [])
    if case.get("transition") != TRANSITIONS[tag] or len(rows) != 1:
        return "unknown", "missing_or_inconsistent_transition"
    row = rows[0]
    if row.get("slot") != 0 or tuple(row.get(key) for key in ("origin", "length", "old_ended")) != shape:
        return "unknown", "missing_or_inconsistent_owner_relation"

    same = (caller["result_root"], caller["result_generation"]) == (
        caller["input_root"], caller["input_generation"]
    )
    expected_same = row["origin"] == "actual"
    same_root = caller["result_root"] == caller["input_root"]
    if expected_same and not same:
        return "unknown", "wrong_actual_origin"
    if not expected_same and same_root:
        return "unknown", "fresh_region_does_not_match"
    if caller["input_still_live"] != expected_same:
        return "unknown", "input_liveness_disagrees"
    length = caller[row["length"]]
    if type(length) is not int or type(caller["index"]) is not int or length < 0 or caller["index"] < 0:
        return "unknown", "unproved_nonnegative_bound"
    return ("proved", "within_current_length") if caller["index"] < length else ("refuted", "outside_current_length")

def load_evaluate(summary_path, pin, caller):
    data = summary_path.read_bytes()
    if sha256(data).hexdigest() != pin["artifact_sha256"]:
        return "invalid", "artifact_pin_mismatch"
    summary = json.loads(data)
    if summary.get("body_sha256") != pin["body_sha256"]:
        return "invalid", "body_pin_mismatch"
    if summary.get("schema") != SCHEMA or summary.get("abi") != ABI or pin["abi"] != ABI:
        return "invalid", "schema_or_abi_mismatch"
    return evaluate(summary, caller)

def main():
    summary, pin, query = map(Path, sys.argv[1:])
    decision, reason = load_evaluate(summary, json.loads(pin.read_text()), json.loads(query.read_text()))
    print(json.dumps({"decision": decision, "reason": reason}, separators=(",", ":")))

if __name__ == "__main__":
    main()
