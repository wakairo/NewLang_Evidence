#!/usr/bin/env python3
"""Check proof alternatives and stale facts at one real array access."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
CASES = {
    "two-grounds": (0, "established", "direct guard A; conjunctive guard B"),
    "remove-A": (0, "maintained", "B: equal length and independent literal bound"),
    "remove-B": (0, "maintained", "A: direct relation to span length"),
    "remove-both": (3, "invalidated", "both certificates removed"),
    "equivalent-A-keeps-B": (0, "maintained", "original B still sufficient"),
    "equivalent-A-alone": (0, "reproved", "B removed; modified A checked afresh"),
    "transitive": (0, "established", "i <= j, j < len(s)"),
    "transitive-no-left": (3, "invalidated", "i <= j removed"),
    "transitive-no-right": (3, "invalidated", "j < len(s) removed"),
    "function-result": (0, "established", "cap's result upper bound and local length"),
    "function-result-no-limit": (3, "invalidated", "cap's result no longer bounded"),
    "loop": (0, "established", "loop induction variable with strict guard"),
    "loop-no-strict-bound": (3, "invalidated", "strict comparison weakened"),
    "alias-unwritten": (0, "established", "original Copy sample and length guard"),
    "alias-snapshot": (0, "maintained", "borrowed write changes slot; old Copy sample still used"),
    "alias-reproved": (0, "reproved", "fresh read bounded by new value 0 and length 8"),
    "alias-invalidated": (3, "invalidated", "fresh read of 9 after writing through another reference"),
}
PARENTS = {
    "remove-A": "two-grounds", "remove-B": "two-grounds", "remove-both": "two-grounds",
    "equivalent-A-keeps-B": "two-grounds", "equivalent-A-alone": "two-grounds",
    "transitive-no-left": "transitive", "transitive-no-right": "transitive",
    "function-result-no-limit": "function-result", "loop-no-strict-bound": "loop",
    "alias-snapshot": "alias-unwritten", "alias-reproved": "alias-unwritten",
    "alias-invalidated": "alias-unwritten",
}
A = {"i < len(s)"}
B = {"len(s) == usize(8)", "i < usize(8)"}
ALTERNATIVES = {
    "remove-A": B,
    "remove-B": A,
    "equivalent-A-keeps-B": B,
    "alias-snapshot": {"len(s) == usize(8) && before < usize(8)"},
}
NEW_WITNESS = {
    "equivalent-A-alone": {"len(s) > i"},
    "alias-reproved": {"len(s) == usize(8) && before < usize(8)"},
}
HEADER = re.compile(rb"(?m)^( \* newlangc [^\n]*, sources sha256:)[a-f0-9]{64}$")

def digest(data):
    return sha256(data).hexdigest()

def run(command):
    return subprocess.run(command, capture_output=True, text=True, timeout=30)

def check_binary(cli, flags, source):
    process = run([cli, *flags, source])
    lines = process.stderr.splitlines()
    return (
        process.returncode, process.stdout, [line for line in lines if not line.startswith("SPAN-")],
        [line for line in lines if line.startswith("SPAN-")],
    )

def compile_native(path, out):
    recorded = {}
    for key, options in (
        ("strict", []),
        ("sanitizers", ["-fsanitize=address,undefined", "-fno-sanitize-recover=all",
                        "-fno-omit-frame-pointer", "-fno-pie", "-no-pie"]),
    ):
        command = ["gcc-14","-std=c17","-pedantic-errors","-O1",*options,path,"-o",out]
        compiled = run(command)
        if compiled.returncode:
            raise ValueError(f"{path.name}: {key} build failed\n{compiled.stderr}")
        executed = run([out])
        assert (executed.returncode, executed.stderr) == (0, ""), (path.name, key, executed.stderr)
        recorded[key] = {"exit": executed.returncode, "stdout": executed.stdout}
    return recorded

def evaluate(name, baseline, observed, work):
    source = ROOT / "inputs" / (name + ".nl")
    expected_exit, expected_class, evidence_scope = CASES[name]
    check, check_observer = [check_binary(cli, ["--check"], source) for cli in (baseline, observed)]
    assert check[:3] == check_observer[:3], (name, check[:3], check_observer[:3])
    expected_outputs = [work / (name + suffix + ".c") for suffix in ("", "-observer")]
    for output in expected_outputs:
        output.write_bytes(b"existing named output\n")
    emissions = [
        check_binary(cli, ["--emit-c17-to", target], source)
        for cli, target in zip((baseline, observed), expected_outputs)
    ]
    assert emissions[0][:3] == emissions[1][:3], (name, emissions[0][:3], emissions[1][:3])
    trace = check_observer[3]
    assert trace and emissions[1][3], name
    outputs = [path.read_bytes() for path in expected_outputs]
    assert check[0] == emissions[0][0] == expected_exit, (name, check, emissions[0])
    decisions = {line.rsplit("status=", 1)[-1] for line in trace if line.startswith("SPAN-PROOF ")}
    if expected_exit:
        assert any("[SPAN-ELEMENT-BOUNDS]" in line for line in check[2]) and "refused" in decisions, name
        assert all(data == b"existing named output\n" for data in outputs), name
        empty = work / (name + "-absent.c")
        assert check_binary(baseline, ["--emit-c17-to", empty], source)[0] == expected_exit and not empty.exists(), name
        native = None
    else:
        assert "proved" in decisions, (name, trace)
        assert HEADER.sub(rb"\1<observed-build>", outputs[0], count=1) == HEADER.sub(
            rb"\1<observed-build>", outputs[1], count=1
        ), (name, "observed generated source mismatch")
        native = compile_native(expected_outputs[0], work / (name + "-native"))
    return {
        "source_sha256": digest(source.read_bytes()), "compare_from": PARENTS.get(name),
        "expected_class": expected_class, "scoped_reason": evidence_scope, "check_exit": check[0],
        "c17_exit": emissions[0][0], "diagnostics": check[2], "observed_check": trace,
        "observed_emit": emissions[1][3], "named_output_sha256": [digest(data) for data in outputs],
        "native": native,
    }

def evaluate_recipient(name, record, observed, callee_bound=True):
    if not observed or not callee_bound:
        return "unknown"
    if record["check_exit"]:
        return "invalidated"
    predicates = {line.removeprefix("SPAN-PREDICATE ") for line in observed
                  if line.startswith("SPAN-PREDICATE ")}
    if name in ALTERNATIVES:
        return "maintained" if ALTERNATIVES[name] <= predicates else "unknown"
    if name in NEW_WITNESS:
        return "reproved" if NEW_WITNESS[name] <= predicates else "unknown"
    return "established"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=lambda p: Path(p).resolve())
    parser.add_argument("observer", type=lambda p: Path(p).resolve())
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    records = {}
    with tempfile.TemporaryDirectory() as temp:
        for name in CASES:
            record = evaluate(name, args.baseline, args.observer, Path(temp))
            actual = evaluate_recipient(name, record, record["observed_check"])
            assert actual == record["expected_class"], (name, actual)
            record["evaluation"] = actual
            records[name] = record
            print(name, actual, record["check_exit"], record["c17_exit"], sep="\t")
    # These controls remove the evidence available to an audit recipient. The ordinary compiler outcomes remain recorded.
    unknowns = {
        "missing-guard-record": {"evaluation": evaluate_recipient("two-grounds", records["two-grounds"], []),
                                 "source": "two-grounds", "record": []},
        "missing-callee-body-binding": {
            "evaluation": evaluate_recipient("function-result", records["function-result"],
                                            records["function-result"]["observed_check"], callee_bound=False),
            "source": "function-result", "record": {"required": "fixed cap body", "provided": None},
        },
    }
    assert all(row["evaluation"] == "unknown" for row in unknowns.values())
    result = {
        "baseline_sha256": digest(args.baseline.read_bytes()),
        "observer_sha256": digest(args.observer.read_bytes()),
        "fixtures": records,
        "recipient_controls": unknowns,
    }
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")

if __name__ == "__main__":
    main()
