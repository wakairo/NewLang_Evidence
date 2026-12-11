import collections
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
FINAL = ROOT / "mapped"
FIRST = ROOT / "first-unmapped"
FROZEN = ROOT / "frozen/tests/r-trial10-ordinary-if"
LANES = tuple(f"{host}-{opt}" for host in ("gcc", "clang") for opt in ("O0", "O2"))
TRACE = re.compile(rb"R10 ([a-z][a-z_0-9]*) ([0-9]+)\n")
REASONS = {
    "N01-ACTUAL": "P3-TYPE-MISMATCH",
    "N01-DIRECT-ELSE-IF": "P13-IF-ELSE-BLOCK",
    "N01-DIVISOR": "USIZE-DIVISION-ZERO",
    "N01-NO-ELSE": "P13-IF-ELSE",
    "N01-NO-LOOP": "P14-CONTROL-CONTEXT",
    "N01-NOMINAL": "P13-IF-RESULT",
    "N01-PREDICATE": "P13-IF-CONDITION",
    "N01-RANGE": "V1-U8-LITERAL-RANGE",
    "N01-RETURN": "P9-RETURN-TYPE",
    "N01-SCOPE": "P3-UNKNOWN-BINDING",
    "N01-UNDERFLOW": "USIZE-SUBTRACTION-UNDERFLOW",
}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def load(path):
    return json.loads(path.read_text())

def stream(directory, operation, name):
    return (directory / f"{operation}.{name}").read_bytes()

def outcome(directory, operation, expected):
    result = load(directory / f"{operation}.json")
    assert (result["status"], result["timeout"]) == (expected, False), (directory.name, operation, result)
    return {name: {"bytes": len(data), "sha256": sha(data)}
            for name in ("stdout", "stderr") if (data := stream(directory, operation, name)) is not None}

first, final = load(FIRST / "report.json"), load(FINAL / "report.json")
map_data = load(ROOT / "map.json")
probes = load(ROOT / "expected-probe-digests.json")
oracle = load(FROZEN / "oracle.json")
assert first["binary_sha256"] == final["binary_sha256"]
assert (first["head"], first["tree"]) == (final["head"], final["tree"]) == (map_data["head"], map_data["tree"])
assert [case["id"] for case in oracle["cases"]] == [row["id"] for row in first["cases"]] == [row["id"] for row in final["cases"]]
assert len(oracle["cases"]) == 37
assert (ROOT / "first-unmapped.status").read_text() == (ROOT / "mapped.status").read_text() == "1\n"
assert all(not row["failures"] for row in first["cases"])
assert all(not row["failures"] and not row["pending"] for row in final["cases"])
assert (first["T10-E01-PUBLIC"], first["T10-E03-PUBLIC"]) == (final["T10-E01-PUBLIC"], final["T10-E03-PUBLIC"]) == (1, 0)
counts = collections.Counter()
rows = []
for expected in oracle["cases"]:
    cid = expected["id"]
    final_dir = FINAL / cid
    first_dir = FIRST / cid
    data = {"id": cid, "group": expected["group"], "source_sha256": sha((FROZEN / expected["path"]).read_bytes()), "ordinary_layers": {}}
    for operation, status in (("source", 0 if expected["source"] == "accept" else 3),
                              ("check", expected["check"]), ("emit", expected["emit"])):
        measured = outcome(final_dir, operation, status)
        assert measured == outcome(first_dir, operation, status)
        data["ordinary_layers"][operation] = {"status": status} | measured
    if expected["native"] is None:
        diagnostic = re.search(rb"error\((syntax|semantic)\)\[([^]]+)\]", stream(final_dir, "check", "stderr"))
        assert diagnostic and diagnostic[2].decode() == REASONS[cid]
        assert stream(final_dir, "check", "stderr") == stream(final_dir, "emit", "stderr")
        for label in ("named-existing", "named-absent"):
            outcome(final_dir, label, 3)
            assert not stream(final_dir, label, "stdout")
        assert (final_dir / "existing.c").read_bytes() == b"R trial 10 output sentinel\n"
        assert not (final_dir / "absent.c").exists() and not (final_dir / "absent.c").is_symlink()
        data["negative"] = {"diagnostic_code": diagnostic[2].decode(), "named_existing_preserved": True, "named_absent_preserved": True}
        counts["negatives"] += 1
    else:
        positive_probes = probes[cid]
        assert data["source_sha256"] == positive_probes["source_sha256"]
        guest = (final_dir / "guest.c").read_bytes()
        assert guest == (first_dir / "guest.c").read_bytes() == stream(final_dir, "emit", "stdout")
        assert sha(guest) == positive_probes["emission_sha256"]
        assert sha((final_dir / "probe.c").read_bytes()) == positive_probes["probe_sha256"]
        counts["positives"] += 1
        data["artifacts"] = positive_probes
        data["lanes"] = {}
        first_trace = None
        for lane in LANES:
            outcome(final_dir, f"{lane}-build", 0)
            outcome(final_dir, f"{lane}-probe-build", 0)
            plain = outcome(final_dir, f"{lane}-run", 0)
            observed = outcome(final_dir, f"{lane}-probe-run", 0)
            assert plain == outcome(first_dir, f"{lane}-run", 0)
            assert plain["stdout"]["bytes"] == plain["stderr"]["bytes"] == observed["stdout"]["bytes"] == 0
            actual_trace = stream(final_dir, f"{lane}-probe-run", "stderr")
            measured = {key: [] for key in expected["observations"]}
            order = []
            for line in actual_trace.splitlines(keepends=True):
                match = TRACE.fullmatch(line)
                assert match
                key = match[1].decode()
                measured[key].append(int(match[2]))
                order.append(key)
            assert measured == expected["observations"], (cid, lane, measured)
            if "order" in expected:
                assert order == expected["order"]
            assert load(final_dir / f"{lane}-observed.json") == {"values": measured, "order": order, "exit": 0}
            if first_trace is None:
                first_trace = actual_trace
                data["observations"] = {"values": measured, "order": order, "exact_order_required": "order" in expected}
            else:
                assert actual_trace == first_trace
            data["lanes"][lane] = {"plain_exit": 0, "observed_exit": 0,
                                  "plain_output": plain, "observed_output": observed}
            counts["plain_exits"] += 1
            counts["observed_exits"] += 1
            counts["read_only_trace_events"] += len(order)
            counts["ordered_lanes"] += int("order" in expected)
    rows.append(data)

assert counts["positives"] == 26 and counts["negatives"] == 11
assert counts["plain_exits"] == counts["observed_exits"] == 104
assert counts["ordered_lanes"] == 16
early = ROOT / "early"
for label, status in (("T10-E01-PUBLIC", 1), ("T10-E03-PUBLIC", 0)):
    assert (early / f"{label}.status").read_text() == f"{status}\n"
    for name in ("stdout", "stderr"):
        assert stream(early, label, name) == stream(FIRST, label, name) == stream(FINAL, label, name)
assert (early / "E01-exact.status").read_text() == "0\n" and not (early / "E01-exact.stderr").read_bytes()
e01_trace = (early / "E01-exact.stdout").read_bytes()
assert e01_trace == (b"E01 first_before=0 second_before=0 wrong_field=3 foreign_view=3 first_after=0 second_after=0\n"
                     b"E01_EXACT_STATUS_PASS\n")
summary = {
    "head": final["head"], "tree": final["tree"], "first_unmapped_report_sha256": sha((FIRST / "report.json").read_bytes()),
    "mapped_report_sha256": sha((FINAL / "report.json").read_bytes()), "map_sha256": sha((ROOT / "map.json").read_bytes()),
    "counts": dict(counts), "E01_original_exit": 1, "E03_original_exit": 0,
    "E01_exact_statuses": [0, 0, 3, 3, 0, 0], "E01_exact_exit": 0, "E01_exact_stdout_sha256": sha(e01_trace),
    "rows": rows,
}
(ROOT / "verified-results.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps({key: value for key, value in summary.items() if key != "rows"}, indent=2))
