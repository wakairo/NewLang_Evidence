"""Native observations for the ordinary checked IF edges.

The original Trial 8 files and their CHECK oracles are immutable. Instrument
the already emitted private C carriers and run the uninstrumented C too.
"""

import hashlib
from pathlib import Path
import re
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory


TESTS = Path("/workspace/p1544-6afecbd5/p2177-phase2/../p2177-checked-if-lowering/tests")
R = TESTS / "r-trial8-check-if"
P = TESTS / "p2175"
SUPPORT = runpy.run_path(str(TESTS / "p1984" / "run.py"))
emit = SUPPORT["emit"]

# An explicit Return inside an IF has a different C path from a normal
# function epilogue. Observe it and the stores at the point of execution.
RETURN = re.compile(r"^( {8,})return(?: [^;\n]*)?;$", re.M)
CHANGE = re.compile(r"^( +)\*nl_local_\d+ = nl_incoming_\d+;$", re.M)
MAIN = re.compile(r"^int main\(void\)\n\{\n    nl_fn_(\d+)\(\);\n", re.M)
LOCAL = re.compile(r"^    (?:const )?\w+ (nl_local_\d+) = ", re.M)
CALL = re.compile(r"^    const \w+ (nl_call_\d+) = nl_fn_\d+\(", re.M)
MAIN_ITEM = re.compile(r"[{}]|\blet\s+(\w+)\s*=")


def main_bindings(source):
    source_main = source.split("fn main()", 1)[1]
    depth = 0
    for token in MAIN_ITEM.finditer(re.sub(r"//[^\n]*", "", source_main)):
        if token[0] == "{":
            depth += 1
        elif token[0] == "}":
            depth -= 1
            if depth == 0:
                return
        elif depth == 1:
            yield token[1]



def values(name, *parts):
    return {f"{name}.{member}": value for member, value in parts}


def product(name, *members):
    return values(name, *((f"f{i}", item) for i, item in enumerate(members)))


def port(first=12, second=79, final=88, sibling=95):
    return {
        "first": first, "after_first": 79, "preserved_first": sibling,
        "second": second, "after_second": final, "preserved_second": sibling,
    }


def mixed(first, second, third, fourth):
    return {
        "first": first, "second": second, "third": third, "fourth": fourth,
        "first_current": 127, "second_current": 179,
        "third_current": 211, "fourth_current": 223,
        "first_sibling": 19, "second_sibling": 23,
        "third_sibling": 29, "fourth_sibling": 31,
    }


def only_current():
    return {key: value for key, value in port().items()
            if key not in ("first", "second")}


R_CASES = (
    ("M01", "two-normal", 2, 0, {
        **values("left", ("f0.f0", 41), ("f0.f1.f0", 19), ("f0.f1.f1", 513),
                 ("f1.f0", 29), ("f1.f1", 701), ("f2", 109),
                 ("f3.f0", 19), ("f3.f1", 513)),
        **values("right", ("f0.f0", 53), ("f0.f1.f0", 19), ("f0.f1.f1", 513),
                 ("f1.f0", 31), ("f1.f1", 887), ("f2", 109),
                 ("f3.f0", 19), ("f3.f1", 513)),
    }),
    ("M02", "unilateral", 1, 0, {
        **product("@0", 16, 67, 91), **product("@1", 16, 16, 91),
    }),
    ("M03", "unchanged", 0, 0, {"@0": 23}),
    ("M04", "mixed-return", 4, 2, {
        "@0": 61, "@1": 47, **product("@2", 57, 17), **product("@3", 73, 94),
    }),
    ("M05", "all-return", 2, 2, {"@0": 79, "@1": 88}),
    ("M06", "nested", 2, 1, {"@0": 68, "@1": 38, "@2": 24}),
)

P_CASES = (
    ("M08", "two-updates", 2, 0, {
        **values("first", ("f0.f0", 51), ("f0.f1", 23), ("f1.f0", 281),
                 ("f1.f1", 89), ("f2", 67), ("f3", 31)),
        **values("second", ("f0.f0", 51), ("f0.f1", 23), ("f1.f0", 491),
                 ("f1.f1", 143), ("f2", 67), ("f3", 93)),
        **product("original", 51, 23),
    }),
    ("M09", "normal-three-fields", 2, 0, {**port(), "port.f2": 7}),
    ("M10", "two-normal-scalar-comparison", 1, 0, {
        **product("@0", 16, 67, 91), **product("@1", 16, 16, 91),
    }),
    ("M11", "two-normal-scalars", 1, 0, {
        **product("@0", 16, 67, 91), **product("@1", 16, 16, 91),
    }),
    ("M12", "normal-and-return", 4, 2, {
        **product("first", 107, 197, 131, 1),
        **product("second", 107, 277, 131, 0),
        **product("third", 107, 571, 131, 0),
        **product("fourth", 107, 631, 131, 2), "original": 107,
    }),
    ("M13", "mixed-caller-change", 4, 2, mixed(73, 73, 73, 73)),
    ("M14", "mixed-three-fields", 4, 2, {
        **mixed(73, 73, 73, 73),
        **{f"{name}_port.f2": 301 for name in ("first", "second", "third", "fourth")},
    }),
    ("M15", "mixed-unit", 2, 1, only_current()),
    ("M16", "mixed-distinct-types", 4, 2, mixed(73, 1, 73, 73)),
    ("M17", "mixed-unchanged-edges", 1, 0, {
        "result": 11, "first_current": 97, "second_current": 23,
        "first_sibling": 95, "second_sibling": 96,
    }),
    ("M18", "mixed-scalar-comparison", 2, 1, only_current()),
    ("M19", "mixed-scalar-families", 2, 1, {
        "first_result": 4, "second_result": 5,
        "current_first": 97, "current_second": 107, "first_sibling": 95, "second_sibling": 96,
    }),
    ("M20", "mixed-local-scalars", 0, 1, {}),
    ("M21", "return-both-updates", 2, 2, {
        **product("first", 73, 127, 19), **product("second", 73, 179, 19), "original": 73,
    }),
    ("M22", "all-return-caller-change", 2, 2, port()),
    ("M23", "all-return-sequential-change", 4, 2, {
        "first": 127, "second": 179, "left_current": 129, "right_current": 181,
        "left_sibling": 19, "right_sibling": 23,
    }),
    ("M24", "all-return-mixed-sibling", 2, 2, port()),
    ("M25", "all-return-disjoint-roots", 1, 1, {
        "old": 12, "first_mode": 79, "second_mode": 34, "first_sibling": 95, "second_sibling": 96,
    }),
    ("M26", "all-return-three-fields", 2, 2, {**port(), "port.f2": 7}),
    ("M27", "all-return-one-field", 2, 2, {
        "first": 12, "second": 79, "after_first": 79, "after_second": 88,
    }),
    ("M28", "all-return-four-fields", 2, 2, {**port(), "id": 37, "port.f2": 7}),
    ("M29", "all-return-unchanged-arm", 1, 2, port(second=61, final=79)),
    ("M30", "all-return-three-targets", 2, 1, {
        "old": 12, "first_mode": 79, "second_mode": 34, "third_mode": 57,
        "first_sibling": 95, "second_sibling": 96, "third_port.f1": 97,
    }),
    ("M31", "all-return-two-children", 1, 1, {"old": 12, "first_mode": 79, "first_sibling": 95}),
    ("M32", "all-return-usize-field", 2, 2, {**port(second=279, final=288), "after_first": 279}),
    ("M33", "all-return-unit", 2, 2, only_current()),
    ("M34", "all-return-bool-field", 1, 1, {"old": 0, "current": 1, "sibling": 95, "port.f2": 7}),
    ("M35", "all-return-scalar-comparison", 2, 2, only_current()),
    ("M36", "all-return-scalars", 2, 2, {
        "first_result": 4, "second_result": 5,
        "current_first": 97, "current_second": 107, "first_sibling": 95, "second_sibling": 96,
    }),
)


def instrument(code, source, changes, returns, expected, early=False):
    text = code.decode()
    main = MAIN.search(text)
    assert main, text
    body = f"static void nl_fn_{main[1]}(void)\n{{\n"
    start = text.index(body) + len(body)
    finish = text.index("\n}\n", start)
    generated = text[start:finish]
    candidates = list(main_bindings(source))
    locals_found = LOCAL.findall(generated)
    assert len(candidates) == len(locals_found), (candidates, locals_found)
    loc = dict(zip(candidates, locals_found, strict=True))
    loc.update({f"@{i}": name for i, name in enumerate(CALL.findall(generated))})
    checks = []
    for name, value in expected.items():
        base, dot, suffix = name.partition(".")
        checks.append(f"    if ({loc[base]}{dot}{suffix} != {value}) abort();\n")
    if early:
        marker = "        return;"
        assert generated.count(marker) == 1
        checks = ["        if (" + loc["destination"] + ".f0 != 62 || "
                  + loc["destination"] + ".f1 != 211) abort();\n"]
        index = start + generated.index(marker)
    else:
        index = start + generated.rindex("    return;")
    text = text[:index] + "".join(checks) + text[index:]
    text = RETURN.sub(lambda x: x[1] + "++seen_exits;\n" + x[0], text)
    text = CHANGE.sub(lambda x: x[1] + "++seen_changes;\n" + x[0], text)
    entry = MAIN.search(text)
    text = (text[:entry.end()]
            + f"    if (seen_changes != {changes} || seen_exits != {returns}) abort();\n"
            + text[entry.end():])
    return ("#include <stdlib.h>\nstatic unsigned seen_changes, seen_exits;\n"
            + text).encode()


def native(folder, host, sanitizer, code, mode, expected=b""):
    src = folder / f"{mode}.c"
    src.write_bytes(code)
    flags = ["-std=c17", "-pedantic-errors", "-Wall", "-Wextra", "-Werror"]
    if sanitizer != "none":
        flags += [f"-fsanitize={sanitizer}", "-fno-sanitize-recover=all"]
    if sanitizer == "address":
        flags += ["-fno-pie", "-no-pie"]
    for opt in ("-O0", "-O2"):
        dest = folder / f"{mode}{opt}"
        subprocess.run([host, *flags, opt, src, "-o", dest], check=True, timeout=60)
        run = subprocess.run([dest], capture_output=True, timeout=30)
        assert run.returncode == 0 and run.stdout == expected and not run.stderr, (
            src, opt, run.returncode, run.stdout, run.stderr
        )


def positive(folder, compiler, host, sanitizer, source, changes, returns, expected, early=False):
    folder.mkdir()
    code = emit(compiler, folder, source, True)
    native(folder, host, sanitizer, code, "plain")
    native(folder, host, sanitizer,
           instrument(code, source, changes, returns, expected, early), "observed")


def legacy(folder, compiler, host, sanitizer):
    folder.mkdir()
    text = (R / "older-field.nl").read_text()
    code = emit(compiler, folder, text, True)
    assert len(code) == 1352
    assert hashlib.sha256(code).hexdigest() == "4c4b541d6f196d5d5eb42c858cf84bc213f0190d2b3e2fcc83aebe59088ada47"
    native(folder, host, sanitizer, code, "plain")
    fields = re.findall(rb"^    const uint8_t (nl_local_\d+) = nl_local_\d+\.f[01];$", code, re.M)
    assert len(fields) == 2 and code.count(b"    (void)0;\n}") == 1
    observation = (b'    printf("%u,%u\\n", (unsigned)' + fields[0]
                   + b", (unsigned)" + fields[1] + b");\n")
    instrumented = b"#include <stdio.h>\n" + code.replace(
        b"    (void)0;\n}", observation + b"    (void)0;\n}")
    native(folder, host, sanitizer, instrumented, "observed", b"71,13\n")


def input_for(field_type, count, placement, spelling):
    aliases = ("rate", "value", "mode")
    field_name = aliases[spelling]
    if field_type == "bool":
        definitions = ("    let initial = usize(4) < usize(1);\n"
                       "    let incoming = usize(1) < usize(4);\n")
    else:
        first, second = (12, 67) if field_type == "u8" else (513, 701)
        definitions = f"    let initial = {field_type}({first});\n    let incoming = {field_type}({second});\n"
    extras = [("marker", "u8", "u8(91)"), ("serial", "usize", "usize(307)"),
              ("tag", "u8", "u8(37)")][:count - 1]
    fields = [(field_name, field_type, "initial"), *extras]
    if spelling == 1 and count >= 2:
        fields = [*extras, fields[0]]
    decl = ", ".join(f"{name}: {kind}" for name, kind, _ in fields)
    order = list(reversed(fields)) if spelling == 2 else fields
    init = ", ".join(f"{name}: {val}" for name, _, val in order)
    result_decl = ", ".join([f"previous: {field_type}", f"current: {field_type}",
                             *(f"{name}: {kind}" for name, kind, _ in extras)])
    result_init = ", ".join(["previous: displaced", f"current: dial@{field_name}",
                             *(f"{name}: dial@{name}" for name, _, _ in extras)])
    decoration = "usize(1) < usize(4);"
    helper = "\n".join([
        "fn sample(choose: bool) -> Sample {", definitions.rstrip(),
        f"    let dial = Dial {{ {init} }};",
        "    let displaced = if (choose) {",
        *([f"        {decoration}"] if placement == 1 else []),
        f"        loan_write(dial@{field_name}) {{ |slot|",
        *([f"            {decoration}"] if placement == 2 else []),
        "            replace(slot, incoming)",
        "        }",
        "    } else {",
        f"        dial@{field_name}",
        "    };",
        f"    Sample {{ {result_init} }}",
        "}",
    ])
    decls = f"struct Dial {{ {decl} }}\nstruct Sample {{ {result_decl} }}"
    groups = [helper, decls] if spelling == 2 else [decls, helper]
    groups.append("""fn main() -> unit {
    let yes = usize(1) < usize(4);
    let no = usize(4) < usize(1);
    let changed = sample(yes);
    let kept = sample(no);
    changed;
    kept;
    unit
}""")
    return "\n\n".join(groups) + "\n"


def generated_pairwise():
    types = ("u8", "usize", "bool")
    declared = (1, 2, 4)
    incoming = ((12, 67), (513, 701), (0, 1))
    for i, kind in enumerate(types):
        for j, fields in enumerate(declared):
            text = input_for(kind, fields, (i+j) % 3, (i+2*j) % 3)
            original, updated = incoming[i]
            siblings = (91, 307, 37)[:fields-1]
            expected = {
                **product("changed", original, updated, *siblings),
                **product("kept", original, original, *siblings),
            }
            yield f"M{39 + 3*i + j}", text, 1, 0, expected


def main(compiler, host, sanitizer):
    compiler = Path(compiler).resolve()
    with TemporaryDirectory(prefix="p2177-checked-if-") as directory:
        root = Path(directory)
        for collection, cases in ((R, R_CASES), (P, P_CASES)):
            for case_id, source, changes, returns, expected in cases:
                positive(root / case_id, compiler, host, sanitizer,
                         (collection / f"{source}.nl").read_text(),
                         changes, returns, expected, early=case_id == "M20")
                print(case_id, source, flush=True)
        legacy(root / "M07", compiler, host, sanitizer)
        original = (TESTS / "p713" / "one_true.nl").read_text()
        anchor = "   loan_write(alarm@threshold)"
        assert original.count(anchor) == 1
        for case_id, stmt in (
            ("M37", "   usize(1) < usize(4);\n"),
            ("M38", "   let numerator=usize(23);\n   numerator % usize(5);\n"),
        ):
            positive(root / case_id, compiler, host, sanitizer,
                     original.replace(anchor, stmt + anchor), 1, 0,
                     {"prior": 8, "present": 64, "retained": 193})
            print(case_id, flush=True)
        for case_id, text, changes, returns, expected in generated_pairwise():
            positive(root / case_id, compiler, host, sanitizer, text, changes, returns, expected)
            print(case_id, flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])

