"""P-side local replay of the frozen observer, with independent row receipts."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import subprocess

root = Path.cwd()
stage = root.parent / "p2177-phase2"
frozen = runpy.run_path(str(root / "tests/r-trial9-native-if/run.py"))
args = argparse.ArgumentParser()
args.add_argument("directory", type=Path)
args.add_argument("--compiler", type=Path, default=stage / "fast/newlangc")
args.add_argument("--clang", default=str(stage / "clang"))
config = args.parse_args()
dest = config.directory.resolve()
dest.mkdir()
sources = dest / "sources"
sources.mkdir()
bundle, _ = frozen["materialize"](sources)
flags = frozen["FLAGS"]
baseline = stage / "newlangc-baseline"
read_tree = frozen["ast_nodes"]

C_BODY = re.compile(r"^static (\w+) (nl_fn_\d+)\([^;\n]*\)\n\{\n(.*?)^\}", re.M | re.S)
CALL = re.compile(r"\b(nl_fn_\d+)\(")
STRUCT = re.compile(r"struct\s+(\w+)\s*\{([^}]*)\}")
SOURCE_FUNCTION = re.compile(r"\bfn\s+(\w+)\([^)]*\)\s*->\s*(\w+)")
C_CARRIER = re.compile(r"typedef struct \{ ([^}]+)\} (nl_type_\d+);")

def mapping_for(source, code, observations):
    """Read declaration order in NewLang and the observed C return carrier."""
    names = {label: dict(re.findall(r"(\w+)\s*:\s*(\w+)", block))
             for label, block in STRUCT.findall(source)}
    types = dict(SOURCE_FUNCTION.findall(source))
    definitions = {symbol: (result, body)
                   for result, symbol, body in C_BODY.findall(code)}
    entry = re.search(r"\nint main\(void\)\n\{\n    (nl_fn_\d+)\(\);", code)[1]
    main = re.search(r"\bfn\s+main\(\)\s*->\s*unit\s*\{(.*)", source, re.S)[1]
    expected_calls = [s for s in re.findall(r"(?<!\w)(\w+)\(", main) if s in types]
    actual_calls = CALL.findall(definitions[entry][1])
    assert len(expected_calls) == len(actual_calls), (expected_calls, actual_calls)
    protocols = {}
    for logical, symbol in zip(expected_calls, actual_calls):
        assert protocols.setdefault(logical, symbol) == symbol
    c_records = {label: dict((member, typ) for typ, member in re.findall(r"(\w+)\s+(f\d+);", contents))
                 for contents, label in C_CARRIER.findall(code)}
    source_scalars = {"u8": "uint8_t", "byte": "uint8_t", "usize": "size_t",
                      "bool": "_Bool", "unit": "uint8_t"}
    fields = {}
    funcs = {}
    for o in observations:
        logical = o["fn"]
        funcs[logical] = symbol = protocols[logical]
        assert symbol in definitions
        for path in o["fields"]:
            logical_type = types[logical]
            c_type = definitions[symbol][0]
            steps = []
            for component in path.split(".") if path else []:
                record = names[logical_type]
                index = list(record).index(component)
                right = "f" + str(index)
                next_c = c_records[c_type][right]
                logical_type = record[component]
                steps.append(component)
                assert fields.setdefault(".".join(steps), right) == right
                if logical_type in source_scalars:
                    assert next_c == source_scalars[logical_type]
                c_type = next_c
    return {"functions": funcs, "fields": fields}

prepared = {}
results = {}
for row in bundle["cases"]:
    ident = row["id"]
    folder = dest / ident
    source = sources / (ident + ".nl")
    directory = folder / "first"
    pcheck, check, checkerr, infra_check = frozen["invoke"](directory, "check", [config.compiler, "--check", source])
    rc, emitted, error, infra = frozen["invoke"](directory, "candidate-emit", [config.compiler, source])
    ob, previous, previous_error, legacy_infra = frozen["invoke"](directory, "baseline-emit", [baseline, source])
    receipt = {"check": pcheck, "emit": rc, "length": len(emitted), "baseline": ob,
               "stdout_sha256": hashlib.sha256(emitted).hexdigest(),
               "equal": (emitted == previous) if ob == 0 and previous else None}
    results[ident] = receipt
    if not (pcheck or rc or infra or infra_check or legacy_infra):
        generated = folder / "candidate.c"
        generated.write_bytes(emitted)
        prepared[ident] = mapping_for(source.read_text(), emitted.decode(), row["observations"])
    elif rc != 0 and emitted:
        raise RuntimeError(f"{ident} partial output on refusal")
frozen["dump"](dest / "preobservation-mapping.json", prepared)
frozen["dump"](dest / "gate1.json", results)

limit = int(os.environ.get("P2177_R_OBSERVATION_LIMIT", "46"))
for row in bundle["cases"][:limit]:
    ident = row["id"]
    if ident not in prepared:
        print(ident, results[ident], flush=True)
        continue
    folder = dest / ident
    generated = folder / "candidate.c"
    adapter, expected = frozen["make_adapter"](folder, generated, row["observations"],
                                               prepared[ident], config.clang)
    (folder / "expected.stdout").write_bytes(expected)
    result = results[ident]
    result["native"] = {}
    for cc, label in (("gcc", "gcc"), (config.clang, "clang")):
        for opt in ("O0", "O2"):
            for stage_label, code, expect in (("ordinary", generated, b""),
                                                ("observed", adapter, expected)):
                test = f"{label}-{opt}-{stage_label}"
                binary = folder / test
                rc, _, _, infra = frozen["invoke"](folder, test + "-build",
                    [cc, *flags, "-" + opt, code, "-o", binary])
                if not rc and not infra:
                    rc, out, err, infra = frozen["invoke"](folder, test + "-run", [binary])
                    result["native"][test] = rc == 0 and not err and out == expect and not infra
                else:
                    result["native"][test] = False
    print(ident, result, flush=True)
frozen["dump"](dest / "results.json", results)
