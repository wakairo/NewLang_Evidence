from pathlib import Path
import hashlib
import json
import re
import subprocess

root = Path(__file__).resolve().parent
old = root / "old-newlangc"
base = root / "base-newlangc"
fixtures = Path("/workspace/scratch/p2212-trial15/source/tests/p2212")
source = (fixtures / "helper-bound-0.nl").read_text()
cases = {"baseline": source}
changes = [
    ("direct-call", "        let displaced = update_slot(permit, desired);\n        displaced\n", "        update_slot(permit, desired)\n"),
    ("bare-field-read", "    let current = original@limit;\n    let nearby = original@flags;", "    original@limit;\n    original@flags;"),
    ("read-and-copy-statement", "    let nearby = original@flags;", "    let nearby = original@flags;\n    current;\n    nearby;"),
    ("old-discard-use", "    let result = prior;", "    prior;\n    let result = prior;"),
    ("return-prior-direct", "    let result = prior;\n    result", "    prior"),
    ("outer-bare-copy", "    let reported = delivered;", "    delivered;"),
    ("outer-normal-unit", "    return unit;", "    unit"),
    ("outer-implicit-unit", "    return unit;\n", ""),
    ("inner-direct-literal", "update_slot(permit, desired)", "update_slot(permit, u8(143))"),
    ("inner-field-actual", "let desired = u8(143);", "let desired = original@flags;"),
    ("in-loan-copy-new", "        let displaced =", "        let incoming = desired;\n        let displaced ="),
    ("lexical-ref-alias", "        let displaced = update_slot(permit, desired);", "        let alias = permit;\n        let displaced = update_slot(alias, desired);"),
    ("writer-normal-bound-old", "    replace(slot, next)", "    let previous = replace(slot, next);\n    previous"),
    ("writer-explicit-return", "    replace(slot, next)", "    return replace(slot, next);"),
    ("writer-bound-return", "    replace(slot, next)", "    let previous = replace(slot, next);\n    return previous;"),
    ("read-fields-reordered", "    let current = original@limit;\n    let nearby = original@flags;", "    let nearby = original@flags;\n    let current = original@limit;"),
    ("annotated-bindings", "let displaced =", "let displaced: u8 ="),
    ("normal-result-block", "    result\n", "    { result }\n"),
    ("separate-result-block", "    let result = prior;", "    let result = { prior };"),
    ("extra-observation-block", "    let nearby = original@flags;", "    let nearby = original@flags;\n    { current; nearby; };"),
    ("helper-parenthesized", "    result\n", "    (result)\n"),
    ("loan-parenthesized", "        displaced\n", "        (displaced)\n"),
    ("post-loan-read-discard", "    let nearby = original@flags;", "    let nearby = original@flags;\n    original@flags;"),
    ("whole-expression-copies", "    let current = original@limit;", "    let current = original@limit;\n    let current_copy = current;"),
    ("result-shadow-reuse", "    let result = prior;\n    result", "    let prior = prior;\n    prior"),
    ("unrelated-scalar-identity", "    let result = prior;", "    let previous = u8(61);\n    let result = prior;"),
]
for name, old_text, new_text in changes:
    assert source.count(old_text) == 1, name
    cases[name] = source.replace(old_text, new_text)

cases["writer-direct-tail-bound-old"] = cases["direct-call"].replace(
    "    replace(slot, next)", "    let previous = replace(slot, next);\n    previous"
)
cases["direct-plus-bare-field-read"] = cases["direct-call"].replace(
    "    let current = original@limit;\n    let nearby = original@flags;", "    original@limit;\n    original@flags;"
)
cases["copy-new-actual"] = cases["in-loan-copy-new"].replace(
    "update_slot(permit, desired)", "update_slot(permit, incoming)"
)
cases["single-scalar-actual-literal"] = (fixtures / "helper-argument-0.nl").read_text().replace(
    "    let incoming = u8(143);\n    let delivered = refresh_channel(incoming);",
    "    let delivered = refresh_channel(u8(143));"
)
cases["single-scalar-actual-field"] = (fixtures / "helper-argument-0.nl").read_text().replace(
    "    let incoming = u8(143);\n    let delivered = refresh_channel(incoming);",
    "    let incoming = ChannelCell{limit: u8(143), flags: u8(13)};\n"
    "    let delivered = refresh_channel(incoming@limit);"
)
cases["writer-name-order"] = source.replace("update_slot", "adjust_slot")
cases["new-locals"] = source.replace("original", "calibration").replace(
    "previous", "unused"
).replace("prior", "earlier").replace("desired", "next")
cases["record-positional"] = source.replace(
    "ChannelCell{flags: u8(211), limit: u8(61)}", "ChannelCell{limit: u8(61), flags: u8(211)}"
)
cases["other-index"] = (fixtures / "helper-bound-1.nl").read_text()

rows = {}
for name, text in cases.items():
    work = root / "screen" / name
    work.mkdir(parents=True, exist_ok=True)
    path = work / "source.nl"
    path.write_bytes(text.encode())
    out = {}
    for compiler, mode, options in ((old, "old-check", ["--check"]),
                                    (old, "old-c17", []),
                                    (base, "base-c17", []),
                                    (root / "old-writer-probe", "owned", [])):
        p = subprocess.run([compiler, *options, path], capture_output=True, timeout=15)
        (work / f"{mode}.stdout").write_bytes(p.stdout)
        (work / f"{mode}.stderr").write_bytes(p.stderr)
        (work / f"{mode}.status").write_text(f"{p.returncode}\n")
        diag = re.search(rb"\[([^]]+)\]", p.stderr)
        out[mode] = [p.returncode, diag[1].decode() if diag else None]
    rows[name] = {"sha256": hashlib.sha256(text.encode()).hexdigest(), "outcome": out}
    print(name, *(f"{key}={value[0]}{('/' + value[1]) if value[1] else ''}" for key, value in out.items()))
(root / "screen.json").write_text(json.dumps(rows, indent=2) + "\n")
