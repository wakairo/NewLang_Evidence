"""Project the fixed fixture's existing CHECK observations, then reload them.

This fixture adapter is not an authority issuer. The earlier verified fixture
still supplies the completeness and ABI premise. Every trace ID is local to
its own edge. Only scopes checked for this fixture are represented here.
"""
from copy import deepcopy
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from producer import save_summary
from replay import BASE, receive

RESULT_FIELDS = (
    "span", "arm", "sum", "variant", "tag", "payload", "old", "fresh", "want",
    "old_carrier", "need", "length", "number", "known", "old_length",
    "need_value", "need_known", "unentered", "allocation_region",
)
RESULT_EVENTS = {"constructor", "if-edge", "if-result-before-length", "match-edge", "match-result"}
TRANSITIONS = {
    "More": ("grow", 1, 2),
    "Same": ("try_failed", 1, 1),
    "Enough": ("no_attempt", 2, None),
}

def read_trace(path):
    events = {}
    for line in path.read_text().splitlines():
        marker, event, *fields = line.split("\t")
        assert marker == "M30"
        if event in RESULT_EVENTS:
            row = {field: value if field == "tag" else int(value)
                   for field, value in zip(RESULT_FIELDS, fields, strict=True)}
        else:
            row = tuple(map(int, fields))
        events.setdefault(event, []).append(row)
    return events

def unique(records):
    serialized = {json.dumps(row, sort_keys=True) for row in records}
    item, = serialized
    return json.loads(item)

def selected(events, event, tag, need):
    return unique(
        row for row in events[event] if row["tag"] == tag and
        row["need_known"] == 1 and row["need_value"] == need and not row["unentered"]
    )

def observed_case(events, tag):
    action, if_arm, option_arm = TRANSITIONS[tag]
    expected_need = int(if_arm == 1)
    selector = unique(row for row in events["selector"] if row[-2:] == (1, expected_need))
    if_edge = selected(events, "if-edge", tag, expected_need)
    assert (if_edge["arm"], if_edge["span"], if_edge["need"]) == (if_arm, selector[0], selector[2])
    constructor = selected(events, "constructor", tag, expected_need)
    stage = if_edge
    if option_arm is not None:
        stage = selected(events, "match-edge", tag, expected_need)
        merged = selected(events, "match-result", tag, expected_need)
        assert stage["arm"] == option_arm
        assert merged["variant"] == 0 and merged["number"] == stage["number"]
    assert constructor["known"] == stage["known"] == if_edge["known"] == 1
    assert constructor["number"] == stage["number"] == if_edge["number"]
    assert constructor["allocation_region"] == if_edge["allocation_region"] == stage["allocation_region"] == 0

    from_old = constructor["payload"] == constructor["old"]
    from_fresh = constructor["payload"] == constructor["fresh"]
    release = constructor["old_carrier"] == 2  # NL_CARRIER_ENDED
    if from_old:
        assert not from_fresh and not release, tag
        assert constructor["length"] == constructor["old_length"]
        length = "input_length"
    else:
        assert from_fresh and release, tag
        assert any(length_id == constructor["length"] and formal == constructor["want"]
                   for _, _, _, length_id, formal in events["trial"]), tag
        assert any(value == old and old == constructor["old"] for _, value, old in events["release"]), tag
        length = "want"
    case = {"transition": action, "owners": [{
        "slot": 0, "origin": "actual" if from_old else "fresh", "length": length, "old_ended": release,
    }]}
    certificate = {"need": bool(expected_need), "if_arm": if_arm, "allocation_match_arm": option_arm,
                   "constructor": constructor, "checked_edge": stage, "outer_if_edge": if_edge}
    return case, certificate

def parent_summary():
    return json.loads((HERE.parent / "fixture.summary.json").read_text())

def reload_cases(output, summary, pin):
    known = [
        ("success", BASE, "proved"),
        ("failure", BASE | {"tag": "Same", "index": 3}, "proved"),
        ("unneeded", BASE | {"tag": "Enough", "index": 3}, "proved"),
        ("failure_outside_old", BASE | {"tag": "Same"}, "refuted"),
        ("unneeded_outside_old", BASE | {"tag": "Enough"}, "refuted"),
        ("no_generation_from_trace", BASE | {"loan_generation": None}, "unknown"),
        ("no_bound_from_caller", BASE | {"want": None}, "unknown"),
    ]
    with TemporaryDirectory() as isolated:
        isolated = Path(isolated)
        shutil.copyfile(HERE.parent / "receiver.py", isolated / "receiver.py")
        shutil.copyfile(output / "observed.summary.json", isolated / "grow.json")
        out = []
        for label, query, expected in known:
            if query["tag"] in {"Same", "Enough"}:
                query = query | {"result_root": "owner-0", "result_generation": 1, "loan_generation": 1,
                                 "input_still_live": True}
            answer = receive(isolated, query, pin)
            assert answer[0] == expected, (label, answer)
            out.append((label, *answer))
        missing = deepcopy(summary)
        del missing["cases"]["More"]["owners"][0]["length"]
        digest = save_summary(isolated / "grow.json", missing)
        answer = receive(isolated, BASE, pin | {"artifact_sha256": digest})
        assert answer == ("unknown", "missing_or_inconsistent_owner_relation"), answer
        out.append(("no_length_relation_in_artifact", *answer))
    return "".join("\t".join(row) + "\n" for row in out)

def main():
    captures, output = map(Path, sys.argv[1:])
    captures = captures.resolve()
    output = output.resolve()
    output.mkdir()
    need = read_trace(captures / "need.trace.tsv")
    no_need = read_trace(captures / "no-need.trace.tsv")
    cases, certificates = {}, {}
    for tag in TRANSITIONS:
        trace = no_need if tag == "Enough" else need
        cases[tag], certificates[tag] = observed_case(trace, tag)
    summary = parent_summary()
    prior_cases = summary["cases"]
    summary["cases"] = cases  # The receiver consumes these three measured rows.
    assert summary["cases"] == prior_cases
    summary["capture"] = "a138e84e370ce24eceada0b029e7325b43e520b4-check-edges"
    summary["captured_allocation_incarnation"] = False
    digest = save_summary(output / "observed.summary.json", summary)
    pin = {"body_sha256": summary["body_sha256"], "abi": summary["abi"], "artifact_sha256": digest}
    (output / "observed.pin.json").write_text(json.dumps(pin, indent=2, sort_keys=True) + "\n")
    (output / "observation.json").write_text(json.dumps(certificates, indent=2, sort_keys=True) + "\n")
    (output / "receiver.tsv").write_text("case\tdecision\treason\n" + reload_cases(output, summary, pin))

if __name__ == "__main__":
    main()
