"""P replay of the public, independently frozen inputs and oracle."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import runpy
import subprocess
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent
CORPUS = ROOT / "frozen"
FUNCTION = re.compile(r"\bfn (\w+)\([^{}]*\)\s*->\s*\w+\s*\{")
BINDING = re.compile(r"\blet\s+(\w+)(?:\s*\{([^{}]+)\})?\s*=")
C_FUNCTION = re.compile(r"^static \w+ nl_fn_(\d+)\(.*\)$")
C_LOCAL = re.compile(r"^ +(?:const )?\w+ (nl_local_(\d+)) = .*;\s*$")


def binding_end(source, start, end):
    depth = 0
    for delimiter in re.finditer(r"[(){};]", source[start:end]):
        token = delimiter.group()
        if token == ";" and depth == 0:
            return start + delimiter.start()
        if token in "({":
            depth += 1
        elif token in ")}":
            depth -= 1
    raise ValueError("binding terminator absent")


def source_order(source):
    source = re.sub(r"//[^\n]*", "", source)
    functions = {}
    for match in FUNCTION.finditer(source):
        start = match.end()
        depth = 1
        for brace in re.finditer(r"[{}]", source[start:]):
            depth += 1 if brace.group() == "{" else -1
            if depth == 0:
                break
        else:
            raise ValueError("missing source block end")
        events = []
        for local in BINDING.finditer(source, start, start + brace.start()):
            finish = binding_end(source, local.end(), start + brace.start())
            if local[2]:
                for field in re.finditer(r"\w+", local[2]):
                    offset = local.start(2) + field.start()
                    events.append((finish, field.group(), source.count("\n", 0, offset) + 1))
            else:
                events.append((finish, local[1], source.count("\n", 0, local.start(1)) + 1))
        functions[match[1]] = [(key, line) for _, key, line in sorted(events, key=lambda e: e[0])]
    return functions


def map_case(case, source, c_source, placement):
    fn_names, checked = {}, set()
    for line in placement.splitlines():
        role, fn, *values = line.split("\t")
        if role == "function":
            fn_names[int(fn)] = values[0]
        else:
            checked.add((int(fn), int(values[0]), values[1]))
    source_events = source_order(source.decode())
    c_lines = c_source.decode().splitlines()
    locals_in_function = {}
    function = None
    for index, line in enumerate(c_lines):
        header = C_FUNCTION.fullmatch(line)
        if header:
            function = int(header[1])
            locals_in_function[function] = []
        if line == "}":
            function = None
        declaration = C_LOCAL.fullmatch(line)
        if function is not None and declaration:
            locals_in_function[function].append((index + 2, declaration[1], int(declaration[2])))
    sites, elided = [], {}
    keys = set(case["observations"])
    for function, locals_in_c in locals_in_function.items():
        fn = fn_names[function]
        events = source_events[fn]
        if case["id"] == "S05-A" and fn == "forecast":
            events = [(key, line) for key, line in events if key != "impossible_tail"]
            assert not any(key == "impossible_tail" for _, _, key in checked), checked
            assert sum("return nl_local_" in line for line in c_lines) == 3
            elided["impossible_tail"] = "CHECK records three actual return exits and no binding on the unreachable continuation; C contains the same three Return edges."
        assert len(events) == len(locals_in_c), (case["id"], fn, events, locals_in_c)
        for (key, line), (c_line, name, symbol) in zip(events, locals_in_c, strict=True):
            assert (function, symbol, key) in checked, (case["id"], function, symbol, key)
            if key in keys:
                sites.append({"key": key, "line": c_line, "operand": name,
                              "source_line": line, "anchor": c_lines[c_line - 1],
                              "relation": f"Source binding in {fn}; actual CHECK symbol {symbol}, matched to its declaration at the same lexical position in nl_fn_{function}."})
    assert {site["key"] for site in sites} | set(elided) == keys, (case["id"], keys, sites)
    return {"source_sha256": hashlib.sha256(source).hexdigest(),
            "emission_sha256": hashlib.sha256(c_source).hexdigest(),
            "sites": sites, "elided": elided}


def main():
    parser = argparse.ArgumentParser()
    for name in ("compiler", "gcc", "clang", "bridge", "placements", "captured", "output"):
        parser.add_argument(name, type=Path)
    opts = parser.parse_args()
    runner = runpy.run_path(str(CORPUS / "run.py"))
    runner["verify_corpus"]()
    args = SimpleNamespace(newlangc=str(opts.compiler.resolve()), gcc=str(opts.gcc.resolve()),
                           clang=str(opts.clang.resolve()), interface_bridge=str(opts.bridge.resolve()))
    opts.output.mkdir()
    oracle = json.loads((CORPUS / "oracle.json").read_bytes())
    config = {"cases": {}}
    for case in oracle["cases"]:
        if case["native"] is None:
            continue
        source_path = CORPUS / case["path"]
        placements = subprocess.check_output([opts.placements.resolve(), source_path], text=True)
        captured = (opts.captured / case["id"] / "emit.stdout").read_bytes()
        config["cases"][case["id"]] = map_case(case, source_path.read_bytes(), captured, placements)
    runner["write_json"](opts.output / "mapping.json", config)
    results = [runner["execute_case"](args, config, opts.output, case)
               for case in oracle["cases"]]
    for section, paths in {
        "T10-E01-PUBLIC": ["interface-product-if.nl"],
        "T10-E03-PUBLIC": ["interface-rollback.nl", "interface-product-if.nl"],
    }.items():
        status, out, err = runner["capture"](opts.output, section, [args.interface_bridge, "--" + section,
                                            *[str(CORPUS / "fixtures" / name) for name in paths]])
        results.append({"id": section, "status": status, "failures": [] if status == 0 else [out.decode(),err.decode()]})
    runner["write_json"](opts.output / "p-qualification.json", results)
    for case in results:
        print(case["id"], "FAIL " + str(case["failures"]) if case["failures"]
              else "PENDING " + str(case["pending"]) if case.get("pending") else "PASS")
    return any(r["failures"] or r.get("pending") for r in results)


if __name__ == "__main__":
    raise SystemExit(main())
