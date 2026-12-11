import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
FROZEN = ROOT / "frozen/tests/r-trial10-ordinary-if"
RAW = ROOT / "first-unmapped"
HEAD = "61034a574a6598a9fe6104b671e972060ffb2167"
TREE = "92ced4774030a9281880b01812491983345b3650"
CORE_TYPES = {"u8": "uint8_t", "usize": "size_t", "bool": "_Bool", "unit": "void"}
LET = re.compile(r"\blet +(?:(?P<nominal>\w+) *\{(?P<fields>[^{}]+)\}|(?P<name>\w+)) *= *")
SOURCE_FN = re.compile(r"^fn (?P<name>\w+)\((?P<formals>[^)]*)\) -> (?P<type>\w+) \{", re.M)
C_FN = re.compile(r"^static (?P<type>\w+) (?P<name>nl_fn_\d+)\((?P<formals>[^)]*)\)\n\{", re.M)
C_LOCAL = re.compile(r"^(?P<indent> +)const (?P<type>\w+) (?P<name>nl_local_\d+) = (?P<rhs>.+);$", re.M)
BINOP = re.compile(r"(\w+(?:\(\d+\))?) (==|!=|<=|>=|<|>|/|%|\+|\*|-) (\w+(?:\(\d+\))?)")
SIMPLE = re.compile(r"(?P<ty>u8|usize)\((?P<value>\d+)\)")
ALL_RETURN = re.compile(
    r"if \(nl_local_\d+\) \{\n +if \(nl_local_\d+\) \{\n"
    r"[^{}]+return nl_local_\d+;\n +\} else \{\n"
    r"[^{}]+return nl_local_\d+;\n +\}\n +\} else \{\n"
    r"[^{}]+return nl_local_\d+;\n +\}\n\}"
)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def git_blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

def braces(span):
    return span.count("{") - span.count("}")

def sections(text, regex):
    matches = list(regex.finditer(text))
    ends = [item.start() for item in matches[1:]] + [len(text)]
    return [(match, end) for match, end in zip(matches, ends, strict=True)]

def reachable_functions(source):
    definitions = sections(source, SOURCE_FN)
    by_name = {match["name"]: (match, end) for match, end in definitions}
    reachable, pending = set(), ["main"]
    while pending:
        name = pending.pop()
        if name in reachable:
            continue
        reachable.add(name)
        match, end = by_name[name]
        body = source[match.end():end]
        pending.extend(callee for callee in by_name if re.search(rf"\b{callee}\(", body))
    return [(match, end) for match, end in definitions if match["name"] in reachable]

def lets(source, function, end):
    offset = function.start()
    start_line = source.count("\n", 0, offset) + 1
    result = []
    for line_no, raw in enumerate(source[offset:end].splitlines(keepends=True), start_line):
        line = raw.partition("//")[0]
        matches = list(LET.finditer(line))
        if len(matches) > 1:
            assert len(matches) == 2
            assert line[matches[0].end():matches[1].start()].startswith(("if (", "forward_octet(if ("))
            matches.reverse()
        for match in matches:
            layer = braces(source[function.start():offset + match.start()])
            rhs = line[match.end():].strip()
            if match["name"]:
                result.append((match["name"], line_no, layer, rhs, None))
            else:
                for field in match["fields"].split(","):
                    result.append((field.strip(), line_no, layer, rhs.partition(";")[0].strip(), match["nominal"]))
        offset += len(raw)
    return result

def type_layout(source, generated):
    definitions = re.findall(r"^struct (\w+) \{ ([^{}]+) \}$", source, re.M)
    emitted = re.findall(r"^typedef struct \{ (.+) \} (nl_type_\d+);$", generated, re.M)
    assert len(definitions) == len(emitted) <= 1
    if not definitions:
        return CORE_TYPES, {}
    (nominal, fields), = definitions
    (c_fields, c_nominal), = emitted
    source_fields = {}
    for index, field in enumerate(fields.split(",")):
        name, kind = (part.strip() for part in field.split(":"))
        source_fields[name] = (index, kind)
    expected = [f"{CORE_TYPES[kind]} f{index}" for index, kind in source_fields.values()]
    assert list(filter(None, map(str.strip, c_fields.split(";")))) == expected
    for index, _ in source_fields.values():
        assert re.search(rf"_Static_assert\(offsetof\({c_nominal}, f{index}\) == \d+", generated)
    return CORE_TYPES | {nominal: c_nominal}, source_fields

def earlier(name, text):
    items = re.findall(rf"^ +const \w+ {re.escape(name)} = (.+);$", text, re.M)
    assert items, ("missing carrier", name)
    return items[-1]

def join(before, c_type, variable):
    assert re.fullmatch(r"nl_if_value_\d+_\d+", variable)
    assert re.search(rf"^ +{c_type} {variable};$", before, re.M)
    writes = re.findall(rf"^ +{variable} = (.+);$", before, re.M)
    assert writes, variable
    return len(writes)

def scalar(term, known):
    if term in known:
        return known[term]
    match = SIMPLE.fullmatch(term)
    assert match, ("no scalar origin", term)
    return match["value"] if match["ty"] == "u8" else f"((size_t)UINTMAX_C({match['value']}))"

def parameters(call_args):
    result = []
    begin = depth = 0
    for index, token in enumerate(call_args):
        if token in "({":
            depth += 1
        elif token in ")}":
            depth -= 1
        elif token == "," and depth == 0:
            result.append(call_args[begin:index].strip())
            begin = index + 1
    assert depth == 0
    tail = call_args[begin:].strip()
    return result + [tail] if tail else result

def prove_actual(term, actual, before, known, calls):
    if term in known or SIMPLE.fullmatch(term):
        assert actual == scalar(term, known), (term, actual)
    elif (op := BINOP.fullmatch(term)):
        left, operator, right = op.groups()
        expression = earlier(actual, before)
        assert expression == f"{scalar(left, known)} {operator} {scalar(right, known)}", (term, expression)
    elif term.startswith("if ("):
        assert re.fullmatch(r"nl_if_value_\d+_\d+", actual)
        assert re.search(rf"^ +{actual} = ", before, re.M)
    else:
        call = re.fullmatch(r"(\w+)\((.*)\)", term)
        assert call and call[1] in calls, (term, actual)
        prove_call(call[1], call[2], actual, before, known, calls)

def prove_call(name, args, c_result, before, known, calls):
    call = earlier(c_result, before)
    actual_call = re.fullmatch(rf"{calls[name]}\((.*)\)", call)
    assert actual_call, (name, call)
    for source_arg, c_arg in zip(parameters(args), parameters(actual_call[1]), strict=True):
        prove_actual(source_arg, earlier(c_arg, before), before, known, calls)

def provenance(key, rhs, destructure, local, before, types, fields, known, calls):
    carrier = local["rhs"]
    c_type = local["type"]
    expression = rhs.partition(";")[0].strip()
    if destructure:
        index, kind = fields[key]
        pattern = re.fullmatch(rf"(nl_pattern_\d+)\.f{index}", carrier)
        assert c_type == types[kind] and pattern and earlier(pattern[1], before) == known[expression]
        return f"Pattern carrier {pattern[1]} copies {expression} ({known[expression]}) and reads {destructure}.{key} at declaration index {index}, f{index}."
    field_read = re.fullmatch(r"(\w+)@(\w+)", expression)
    if field_read:
        owner, field = field_read.groups()
        index, kind = fields[field]
        assert carrier == f"{known[owner]}.f{index}" and c_type == types[kind]
        return f"The emitted read uses existing object {owner} ({known[owner]}) and its declared field {field}, index {index}, f{index}."
    product = re.fullmatch(r"(\w+) *\{(.*)\}", expression)
    if product:
        nominal, members = product.groups()
        assert c_type == types[nominal]
        actual = re.findall(r"\.f(\d+) = (nl_member_\d+)", earlier(carrier, before))
        expected = [item.strip().split(":") for item in members.split(",")]
        for (field, term), (index, c_member) in zip(expected, actual, strict=True):
            assert int(index) == fields[field][0]
            assert earlier(c_member, before) == scalar(term.strip(), known)
        return f"Label-based constructor maps {tuple(field for field, _ in expected)} to its independently checked declaration indices."
    if expression.startswith("if ("):
        count = join(before, c_type, carrier)
        return f"The continuation reads the emitted join carrier {carrier} after its {count} structurally present normal-edge assignments."
    call = re.fullmatch(r"(\w+)\((.*)\)", rhs.removesuffix(";"))
    if call and call[1] in calls:
        prove_call(call[1], call[2], carrier, before, known, calls)
        return f"The source call to {call[1]} uses {calls[call[1]]}; its actual parameter carriers and actual return carrier {carrier} were checked."
    literal = SIMPLE.fullmatch(expression)
    if literal:
        assert c_type == types[literal["ty"]] and carrier == scalar(expression, known)
        return "The emitted local receives this source literal at the existing source statement."
    binary = BINOP.fullmatch(expression)
    if binary:
        left, operator, right = binary.groups()
        actual = earlier(carrier, before)
        assert actual == f"{scalar(left, known)} {operator} {scalar(right, known)}", (expression, actual)
        return f"The prior C statement evaluates the actual operands as {actual}."
    assert expression in known and carrier == known[expression], (rhs, carrier)
    return f"The initializer reads the existing source binding {expression} from carrier {carrier}."

def map_case(case, row, blobs):
    cid = case["id"]
    source_bytes = (FROZEN / case["path"]).read_bytes()
    original = (RAW / cid / "guest.c").read_bytes()
    assert git_blob(source_bytes) == blobs[case["path"]]
    assert sha(source_bytes) == row["source_sha256"]
    assert sha(original) == row["emission_sha256"]
    assert original == (RAW / cid / "emit.stdout").read_bytes()
    source, generated = source_bytes.decode(), original.decode()
    source_fns = reachable_functions(source)
    c_fns = sections(generated, C_FN)
    assert len(source_fns) == len(c_fns)
    types, fields = type_layout(source, generated)
    calls = {s[0]["name"]: c[0]["name"] for s, c in zip(source_fns, c_fns, strict=True)}
    assert re.search(r"^int main\(void\)\n\{\n +" + calls["main"] + r"\(\);\n +return 0;\n\}", generated, re.M)
    lines = generated.splitlines()
    sites, elided, all_bindings = [], {}, []

    for (src, src_end), (c, c_end) in zip(source_fns, c_fns, strict=True):
        known = {}
        assert types[src["type"]] == c["type"]
        src_pars = [item.strip().split(":") for item in src["formals"].split(",") if item.strip()]
        c_pars = re.findall(r"const (\w+) (nl_local_\d+)", c["formals"])
        for (name, kind), (actual_kind, actual_name) in zip(src_pars, c_pars, strict=True):
            assert types[kind.strip()] == actual_kind
            known[name.strip()] = actual_name
        src_lets = lets(source, src, src_end)
        c_locals = list(C_LOCAL.finditer(generated, c.start(), c_end))
        if len(src_lets) != len(c_locals):
            assert cid == "S05-A" and src["name"] == "forecast", (len(src_lets), len(c_locals), src["name"])
            (omitted,) = [binding for binding in src_lets if binding[0] == "impossible_tail"]
            block = generated[c.start():c_end]
            assert not case["observations"][omitted[0]]
            assert block.count("return nl_local_") == 3 and "241" not in block and ALL_RETURN.search(block)
            elided[omitted[0]] = (
                "Both inner arms and the outer else emitted unconditional returns before closing their own branches. "
                "The unreachable source tail has no emitted carrier, so there is no observation site."
            )
            src_lets.remove(omitted)
        for (key, src_line, scope, rhs, destructure), local in zip(src_lets, c_locals, strict=True):
            c_line = generated.count("\n", 0, local.start()) + 1
            assert scope == len(local["indent"]) // 4 == braces(generated[c.start():local.start()]), (key, scope, local[0])
            assert c_line < len(lines)
            anchor = lines[c_line]
            assert anchor == f"{local['indent']}(void){local['name']};", (key, anchor)
            relation = provenance(key, rhs, destructure, local, generated[c.start():local.start()], types, fields, known, calls)
            known[key] = local["name"]
            all_bindings.append((cid, src["name"], str(src_line), key, str(c_line), local["name"], local["rhs"], relation))
            if key in case["observations"]:
                sites.append({
                    "key": key, "source_line": src_line, "line": c_line + 1, "anchor": anchor,
                    "operand": local["name"],
                    "relation": (
                        f"{src['name']} ({c['name']}) source line {src_line} binds {key} at lexical depth {scope}. "
                        f"At C line {c_line} the corresponding declaration finishes initializing {local['name']}; "
                        f"the next statement is in the same live scope and controlling edge. {relation}"
                    ),
                })
    assert {site["key"] for site in sites} | set(elided) == set(case["observations"])
    return {"source_sha256": sha(source_bytes), "emission_sha256": sha(original), "sites": sites, "elided": elided}, all_bindings

def main():
    oracle_data = (FROZEN / "oracle.json").read_bytes()
    assert git_blob(oracle_data) == "f414f3143a30b806b001387646a7614a241654d5"
    oracle = json.loads(oracle_data)
    manifest = json.loads((FROZEN / "manifest.json").read_text())
    report = json.loads((RAW / "report.json").read_text())
    assert (report["head"], report["tree"]) == (HEAD, TREE)
    first = {case["id"]: case for case in report["cases"]}
    cases, review = {}, []
    for case in oracle["cases"]:
        if case["native"] is None:
            continue
        try:
            cases[case["id"]], rows = map_case(case, first[case["id"]], manifest["git_blobs"])
            review.extend(rows)
        except (AssertionError, ValueError) as error:
            print(f"{case['id']}: {error}", file=sys.stderr)
    (ROOT / "mapping-audit.tsv").write_text("\n".join("\t".join(row) for row in review) + "\n")
    (ROOT / "map-draft.json").write_text(json.dumps({"head": HEAD, "tree": TREE, "cases": cases}, indent=2) + "\n")
    print(f"mapped={len(cases)} sites={sum(len(case['sites']) for case in cases.values())} validated_bindings={len(review)}")
    return 0 if len(cases) == 26 else 4

if __name__ == "__main__":
    sys.exit(main())
