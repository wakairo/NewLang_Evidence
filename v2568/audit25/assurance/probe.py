"""Extract and recheck a concrete effect-to-array-access assurance chain."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
BASE = (HERE / "BASE.nl").read_text()
STORE = "store(row@visits, value)"
SLICE = "    let active ="
GUARD = "    if (index >= active_count) { return u8(255); } else { };\n"
VARIANTS = {
    "baseline": BASE,
    "reproved": BASE.replace(STORE, "store(row@bound, usize(4))"),
    "conditional": BASE.replace(STORE, "store(row@bound, value)"),
    "counterexample": BASE.replace(STORE, "store(row@bound, usize(2))"),
}
VARIANTS["guarded"] = VARIANTS["conditional"].replace(SLICE, GUARD + SLICE)


def invoke(command, root, label):
    p = subprocess.run(command, cwd=root, capture_output=True, text=True, timeout=30)
    (root / f"{label}.log").write_text(p.stdout + p.stderr)
    return p


def match(pattern, source):
    found = re.search(pattern, source)
    if not found:
        raise ValueError("The probe only accepts its supported source shape")
    return found.groups()


def dependency(source):
    body = source.split("export(c) fn inspect(", 1)[1].split("export(c) fn witness_bound(", 1)[0]
    fractions = list(re.finditer(r"let (\w+) = loan_read\((\w+)\) \{ \|\w+\| read\(\w+@(\w+)\) \};", body))
    assert len(fractions) == 2
    before, after = fractions
    previous, row, field = before.groups()
    current, row_after, field_after = after.groups()
    assert (row, field) == (row_after, field_after)
    middle = body[before.end():after.start()]
    index, limit = match(r"if \((\w+) >= (\w+) \|\|", middle)
    mids, callee = match(r"loan_write\((\w+)\) \{ \|\w+\| (\w+)\(", middle)
    span, extent = match(r"let (\w+) = subspan\(\w+, usize\(0\), (\w+)\);", body)
    target_span, target_index = match(r"read\(element\((\w+), (\w+)\)\)", body)
    assert (row, previous, current, span, index) == (mids, limit, extent, target_span, target_index)
    return {"callee": callee, "field": field, "index": index, "current": current,
            "chain": [f"{row}.{field} の保持", f"{index} < {current}", f"element({span}, {index})"]}


def effect(source, compiler, root):
    # The same helper bodies are inspected through a safe observer even when the
    # complete access consumer is correctly rejected.
    start = "export(c) fn inspect("
    observer = "export(c) fn witness_bound("
    path = root / "effect.nl"
    path.write_text(source.split(start, 1)[0] + observer + source.split(observer, 1)[1])
    p = invoke([compiler, "--audit-summaries", path], root, "effect")
    assert p.returncode == 0
    rows = [json.loads(line) for line in p.stdout.splitlines()]
    summaries = {row["function"]: row for row in rows if "function" in row}
    assert summaries["store_active"]["effects"] == summaries["relay"]["effects"]
    return summaries


def old_proof_state(dep, summaries):
    row = summaries.get(dep["callee"])
    if not row or not row.get("effects_known"):
        return "unknown"
    for write in row["effects"]:
        if write["kind"] != "Change" or write["parameter"] != "row" or not write["place"]:
            return "unknown"
        if write["place"] == dep["field"]:
            return "invalidated"
    return "retained"


def consumer(compiler, root, source, allowed):
    path = root / "consumer.nl"
    path.write_text(source)
    c = invoke([compiler, "--check", path], root, "check")
    e = invoke([compiler, "--emit-c-library", root / "consumer", path], root, "emit")
    if allowed:
        assert c.returncode == e.returncode == 0
    else:
        assert c.returncode != 0 and e.returncode != 0
        assert "[SPAN-ELEMENT-BOUNDS]" in c.stderr and "[SPAN-ELEMENT-BOUNDS]" in e.stderr
        assert not (root / "consumer.c").exists()
    return {"check": c.returncode, "c17": e.returncode}


def native(root, body, library="consumer"):
    d = root / "driver.c"
    d.write_text(f'#include "{library}.h"\n#include <stdio.h>\n{body}\n')
    p = invoke(["gcc-14", "-std=c17", "-pedantic-errors", "-O2",
                d, root / f"{library}.c", "-o", root / "driver"], root, "gcc")
    assert p.returncode == 0
    p = invoke([root / "driver"], root, "native")
    assert p.returncode == 0
    return p.stdout.strip()


def disposition(previous, check=None, guarded=None, condition=None, witness=None):
    if previous != "invalidated":
        return previous
    if check is None:
        return "invalidated"
    if check["check"] == check["c17"] == 0:
        return "reproved"
    if witness and witness["index"] < witness["old_bound"] and witness["index"] >= witness["new_bound"]:
        return "counterexample"
    if condition and guarded and guarded["check"] == guarded["c17"] == 0:
        return "additional_condition"
    return "unknown"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("newlangc", type=Path)
    parser.add_argument("output", type=Path)
    a = parser.parse_args()
    compiler, out = a.newlangc.resolve(), a.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    deps = {k: dependency(s) for k, s in VARIANTS.items()}
    expected = {"baseline": True, "reproved": True, "conditional": False,
                "guarded": True, "counterexample": False}
    cases = {}
    for name, source in VARIANTS.items():
        root = out / name
        root.mkdir()
        facts = effect(source, compiler, root)
        chain = deps[name]
        states = old_proof_state(chain, facts)
        assert states == ("retained" if name == "baseline" else "invalidated")
        assert old_proof_state(chain, {}) == "unknown"
        cases[name] = {"old_proof": states, "effect": facts[chain["callee"]]["effects"],
                       **consumer(compiler, root, source, expected[name])}
        if expected[name]:
            new = 255 if name == "guarded" else 3
            body = ("int main(void) { uint8_t values[6]={1,2,3,4,5,6};"
                    f"return !(inspect(values,6,2,2)=={new} && inspect(values,6,2,4)==3"
                    " && inspect(values,5,2,4)==255 && inspect(values,6,3,4)==255); }")
            native(root, body)
            cases[name]["valid_native_checks"] = 4

    dep = deps["guarded"]
    assert f"{dep['index']} >= {dep['current']}" in VARIANTS["guarded"]
    # The rejected access is never emitted or run; only the separate, safe reader
    # of the current bound is executed to establish the counterexample.
    bounds = {}
    for name in ("baseline", "counterexample"):
        root = out / name
        p = invoke([compiler, "--emit-c-library", root / "witness", root / "effect.nl"], root, "witness-emit")
        assert p.returncode == 0
        bounds[name] = int(native(root,
            'int main(void) { printf("%zu\\n", witness_bound(4)); }', library="witness"))
    index = 2
    assert index < min(3, bounds["baseline"]) and index >= bounds["counterexample"]
    verified_witness = {"index": index, "length": 6, "old_bound": bounds["baseline"],
                        "new_bound": bounds["counterexample"], "access_executed": False}
    condition = f"{dep['index']} < {dep['current']}"
    outcomes = {
        "effect_only": disposition(cases["reproved"]["old_proof"]),
        "after_recheck": disposition(cases["reproved"]["old_proof"], cases["reproved"]),
        "with_added_condition": disposition(cases["conditional"]["old_proof"], cases["conditional"],
                                              guarded=cases["guarded"], condition=condition),
        "with_concrete_witness": disposition(cases["counterexample"]["old_proof"], cases["counterexample"],
                                              witness=verified_witness),
    }
    assert outcomes == {"effect_only": "invalidated", "after_recheck": "reproved",
                        "with_added_condition": "additional_condition", "with_concrete_witness": "counterexample"}
    result = {"compiler_sha256": hashlib.sha256(compiler.read_bytes()).hexdigest(), "chain": deps["baseline"]["chain"],
              "cases": cases, "outcomes": outcomes, "condition": condition,
              "counterexample": verified_witness,
              "missing_effect": "unknown"}
    (out / "result.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(result["outcomes"], ensure_ascii=False))


if __name__ == "__main__":
    main()
