#!/usr/bin/env python3
"""Observe the precise bound check and classify six scoped changes."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import tempfile
import time

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("baseline", type=Path)
parser.add_argument("observed", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
root = Path(__file__).resolve().parent
scope = root / "inputs"
base_cli = args.baseline.resolve()
observed_cli = args.observed.resolve()


def digest(data):
    return sha256(data).hexdigest()


def without_compiler_identity(data):
    return re.sub(rb"(?m)^( \* newlangc [^\n]*, sources sha256:)[a-f0-9]{64}$",
                  rb"\1<observed-build>", data, count=1)


def run(cli, source, output=None):
    flags = ["--check"] if output is None else ["--emit-c-library", output]
    start = time.perf_counter_ns()
    completed = subprocess.run([cli, *flags, source], capture_output=True, text=True)
    elapsed = (time.perf_counter_ns() - start) / 1_000_000
    stderr = completed.stderr.splitlines()
    return (completed.returncode, completed.stdout,
            [line for line in stderr if not line.startswith("SPAN-")],
            [line for line in stderr if line.startswith("SPAN-")], elapsed)


def evaluate(name, source, contract):
    normal = run(base_cli, source)
    probe = run(observed_cli, source)
    assert normal[:3] == probe[:3], name
    with tempfile.TemporaryDirectory() as work:
        temp = Path(work)
        (temp / "base").mkdir()
        (temp / "observed").mkdir()
        outputs = [temp / key / "export" for key in ("base", "observed")]
        ordinary_emit = run(base_cli, source, outputs[0])
        probe_emit = run(observed_cli, source, outputs[1])
        assert ordinary_emit[:3] == probe_emit[:3], name
        emitted = {}
        for extension in (".h", ".c"):
            reference, observed = [output.with_suffix(extension) for output in outputs]
            assert reference.exists() == observed.exists()
            if ordinary_emit[0] != 0:
                assert not reference.exists()
            else:
                data = reference.read_bytes()
                observed_data = observed.read_bytes()
                assert without_compiler_identity(data) == without_compiler_identity(observed_data), name
                emitted[extension] = {"baseline": digest(data), "observer": digest(observed_data),
                                      "normalized": digest(without_compiler_identity(data))}
        if emitted:
            subprocess.run(["gcc-14", "-std=c17", "-Wall", "-Wextra", "-Werror", "-pedantic",
                            "-c", outputs[0].with_suffix(".c"), "-o", temp / "export.o"], check=True,
                           capture_output=True, text=True)
    return {
        "source_sha256": digest(source.read_bytes()), "contract_sha256": digest(contract.read_bytes()),
        "check": normal[0], "c17_publish": ordinary_emit[0], "generated": emitted,
        "check_observation": probe[3], "publish_observation": probe_emit[3],
        "diagnostics": normal[2], "check_ms": normal[4], "publish_ms": ordinary_emit[4],
    }


def classify(before, after):
    evidence = after["check_observation"]
    if not evidence or before["contract_sha256"] != after["contract_sha256"]:
        return "unknown"
    if after["check"] and any("[SPAN-ELEMENT-BOUNDS]" in line for line in after["diagnostics"]):
        return "invalidated"
    if (after["check"] or after["c17_publish"] or
            not any(line.endswith("status=proved") for line in evidence) or
            not any("proved=1" in line for line in evidence if line.startswith("SPAN-LINEAR "))):
        return "unknown"
    return "maintained_by_fresh_check"


contract = scope / "base.contract"
before = evaluate("base", scope / "base.nl", contract)
assert before["check"] == before["c17_publish"] == 0
cases = {}
for name in ("unrelated", "equivalent", "index-changed", "array-changed", "weakened", "external-contract",
             "no-guard", "missing-record"):
    if name == "missing-record":
        measured = {**before, "check_observation": [], "publish_observation": []}
    elif name == "external-contract":
        measured = evaluate(name, scope / "base.nl", scope / "changed.contract")
    else:
        measured = evaluate(name, scope / f"{name}.nl", contract)
    result = classify(before, measured)
    cases[name] = {**measured, "decision": result}
    print(name, measured["check"], measured["c17_publish"], result, sep="\t")
assert [row["decision"] for row in cases.values()] == [
    "maintained_by_fresh_check", "maintained_by_fresh_check", "invalidated", "invalidated",
    "invalidated", "unknown", "invalidated", "unknown",
]
args.output.write_text(json.dumps({
    "compiler": digest(base_cli.read_bytes()), "observed_compiler": digest(observed_cli.read_bytes()),
    "base": before, "cases": cases,
}, ensure_ascii=False, indent=2) + "\n")
