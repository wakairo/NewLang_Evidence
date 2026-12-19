import hashlib
import json
import shutil
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parent
FIRST = ROOT / "first"
RAW = ROOT / "raw" / "first"
CC = ROOT / "build-first" / "newlangc"
TYPE = "Array<u8,4>"
ARRAY = TYPE + "{u8(19), u8(37), u8(73), u8(81)}"


def context(where, body):
    if where == "plain":
        return body
    if where == "if":
        return f"if (switch == u8(1)) {{\n{body}\n}} else {{ {body_type(body)}(0) }}"
    return (f"loan_{where}(input) {{ |root|\n"
            "let s = array_span(root);\n" + body + "\n}")


def body_type(body):
    return "u32" if "u32" in body else "usize"


def check(typ, fn, actuals):
    lines = []
    for i, (actual, expected) in enumerate(actuals):
        lines.append(f"    let observed{i} = {fn}({actual});")
        lines.append(f"    assert(observed{i} == {typ}({expected}));")
    return "\n".join(lines)


def cases():
    for place in ("plain", "if", "read", "write"):
        arg = f"{ARRAY}, " if place in ("read", "write") else ""
        formal = f"input: {TYPE}, " if arg else ""
        body = context(place, "usize(value)")
        yield f"widen-{place}", f"""
fn widen({formal}value: u8, switch: u8) -> usize {{
    {body}
}}
fn main() -> unit {{
{check('usize', 'widen', [(f'{arg}u8(255), u8(1)', 255), (f'{arg}u8(37), u8(0)', 0 if place == 'if' else 37)])}
    unit
}}
""", "positive"
        for typ in ("usize", "u32"):
            loop = (f"loop (i = {typ}(0)) {{\n"
                    f"    if (i < limit) {{ continue(i + {typ}(1)); }} else {{ break i; }}\n"
                    "}")
            body = context(place, loop)
            yield f"loop-{place}-{typ}-formal", f"""
fn count({formal}limit: {typ}, switch: u8) -> {typ} {{
    {body}
}}
fn main() -> unit {{
{check(typ, 'count', [(f'{arg}{typ}(0), u8(1)', 0), (f'{arg}{typ}(5), u8(1)', 5), (f'{arg}{typ}(6), u8(0)', 0 if place == 'if' else 6)])}
    unit
}}
""", "positive"
            if place in ("read", "write"):
                length = "len(s)" if typ == "usize" else "u32(len(s))"
                yield f"loop-{place}-{typ}-extent", f"""
fn count(input: {TYPE}) -> {typ} {{
    loan_{place}(input) {{ |root|
        let s = array_span(root);
        let limit = {length};
        {loop}
    }}
}}
fn main() -> unit {{
{check(typ, 'count', [(ARRAY, 4)])}
    unit
}}
""", "positive"
    for name, expression in (
        ("call-before-loan", "identity(value)"),
        ("call-in-loan", "loan_read(input) { |root| identity(value) }"),
        ("call-after-loan", "identity(loan_read(input) { |root| value })"),
        ("call-loan-observation", "identity(loan_read(input) { |root| read(element(array_span(root), index)) })"),
        ("call-converted-loan-observation", "as_index(loan_read(input) { |root| read(element(array_span(root), index)) })"),
        ("conversion-in-loan-call", "loan_read(input) { |root| as_index(read(element(array_span(root), index))) }"),
        ("loan-then-loop", "let base = loan_read(input) { |root| as_index(read(element(array_span(root), index))) };\n    loop (i = base) { if (i < limit) { continue(i + usize(1)); } else { break i; } }"),
    ):
        typ = "usize" if "as_index" in expression else "u8"
        exp = 73 if "element(" in expression else 19
        if name == "loan-then-loop":
            exp = 75
        yield name, f"""
fn identity(value: u8) -> u8 {{ value }}
fn as_index(value: u8) -> usize {{ usize(value) }}
fn observe(input: {TYPE}, index: usize, value: u8, limit: usize) -> {typ} {{
    {expression}
}}
fn main() -> unit {{
{check(typ, 'observe', [(f'{ARRAY}, usize(2), u8(19), usize(75)', exp)])}
    unit
}}
""", "positive"
    yield "scan", SCAN, "positive"
    yield "scan-wrong-index", SCAN.replace("element(view, i)", "element(view, start)"), "SPAN-ELEMENT-BOUNDS"
    yield "scan-fallthrough", SCAN.replace("else { break i; }", "else { unit }"), "LOOP-FALLTHROUGH"
    yield "unrepresentable", """
fn report(input: Array<u8,4>, wide: usize) -> u8 {
    loan_read(input) { |root| u8(wide) }
}
fn main() -> unit {
    let result = report(Array<u8,4>{u8(9), u8(10), u8(12), u8(13)}, usize(256));
    result;
    unit
}
""", "NUMERIC-CONVERSION"


SCAN = f"""
struct Reading {{ cursor: usize, value: u8 }}

fn is_marker(value: u8) -> bool {{ value == u8(73) }}

fn scan(input: {TYPE}, start: usize) -> Reading {{
    let position = loan_read(input) {{ |root|
        let view = array_span(root);
        loop (i = start) {{
            if (i < len(view)) {{
                let item = read(element(view, i));
                if (is_marker(item)) {{ break i; }} else {{ continue(i + usize(1)); }}
            }} else {{ break i; }}
        }}
    }};
    let value = loan_read(input) {{ |root|
        let view = array_span(root);
        if (position < len(view)) {{ read(element(view, position)) }} else {{ u8(0) }}
    }};
    Reading{{cursor: position, value: value}}
}}

fn main() -> unit {{
    let input = {ARRAY};
    let found = scan(input, usize(0));
    let limit = scan(input, usize(4));
    let absent = scan(input, usize(3));
    let beyond = scan(input, usize(5));
    let found_at = found@cursor;
    let found_value = found@value;
    let limit_at = limit@cursor;
    let limit_value = limit@value;
    let absent_at = absent@cursor;
    let absent_value = absent@value;
    let beyond_at = beyond@cursor;
    let beyond_value = beyond@value;
    assert(found_at == usize(2));
    assert(found_value == u8(73));
    assert(limit_at == usize(4));
    assert(limit_value == u8(0));
    assert(absent_at == usize(4));
    assert(absent_value == u8(0));
    assert(beyond_at == usize(5));
    assert(beyond_value == u8(0));
    unit
}}
"""


def capture(directory, step, args):
    run = subprocess.run(args, capture_output=True, timeout=45)
    (directory / f"{step}.stdout").write_bytes(run.stdout)
    (directory / f"{step}.stderr").write_bytes(run.stderr)
    (directory / f"{step}.exit").write_text(f"{run.returncode}\n")
    return run


def main():
    FIRST.mkdir(exist_ok=False)
    RAW.mkdir(exist_ok=False)
    manifest = []
    fixtures = list(cases())
    for name in ("array-element-escape", "array-read-mode", "array-other-index"):
        fixtures.append((name, (ROOT / "source" / "tests" / "p2338" / f"{name}.nl").read_text(), "existing-negative"))
    for name, source, expected in fixtures:
        path = FIRST / f"{name}.nl"
        data = source.lstrip("\n").encode()
        path.write_bytes(data)
        log = RAW / name
        log.mkdir()
        check_run = capture(log, "check", [CC, "--check", path])
        result = capture(log, "c17", [CC, path])
        native = []
        if result.returncode == 0 and result.stdout:
            for opt in ("0", "2"):
                exe = log / f"native-O{opt}"
                compile_run = capture(log, f"gcc-O{opt}", [
                    "gcc", "-x", "c", "-std=c17", "-pedantic-errors", "-Wall", "-Wextra", "-Werror", f"-O{opt}",
                    log / "c17.stdout", "-o", exe,
                ])
                code = compile_run.returncode or capture(log, f"native-O{opt}", [exe]).returncode
                native.append(code)
                exe.unlink(missing_ok=True)
        manifest.append(dict(name=name, bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                             oracle=expected, check=check_run.returncode,
                             check_diag=check_run.stderr.decode().splitlines()[:1],
                             c17=result.returncode, c17_bytes=len(result.stdout),
                             c17_diag=result.stderr.decode().splitlines()[:1], native=native))
        print(name, check_run.returncode, result.returncode, native, flush=True)
    (RAW / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
