"""Own #2271 perturbations and their expected observable behavior."""
from hashlib import sha256
from pathlib import Path
import json
import re
import resource
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def helper(body, *, typ="usize", actual="29,6", parameters=None):
    args = ", ".join(f"{typ}({n})" for n in actual.split(","))
    if parameters is None:
        parameters = f"n: {typ}, d: {typ}"
    return f"""fn divide({parameters}) -> {typ} {{
    {body}
}}
fn main() -> unit {{
    let observed = divide({args});
    observed;
    unit
}}
"""


def cases():
    for name, predicate, false_at in (
            ("lt", "usize(0) < d", 0), ("le", "usize(1) <= d", 0),
            ("gt", "d > usize(0)", 0), ("ge", "d >= usize(1)", 0),
            ("eq", "d == usize(6)", 7), ("ne", "d != usize(0)", 0)):
        body = f"assert({predicate});\n    n / d"
        yield f"cmp-{name}", helper(body), 4
        yield f"cmp-{name}-false", helper(body, actual=f"29,{false_at}"), None
    yield ("copy-before-after",
           helper("let source = d;\n    assert(source != usize(0));\n"
                  "    let alias = d;\n    let snapshot = alias;\n    n / snapshot"), 4)
    yield ("different-copy",
           helper("assert(d != usize(0));\n    let snapshot = other;\n    n / snapshot",
                  parameters="n: usize, d: usize, other: usize", actual="29,6,6"),
           "USIZE-DIVISION-NONZERO")
    yield ("block-inner",
           helper("let observed_block = { assert(d != usize(0)); n / d };\n    "
                  "observed_block"), 4)
    yield ("block-normal-continuation",
           helper("{ assert(d != usize(0)); unit };\n    n / d"), 4)
    yield ("block-copy-result",
           helper("let snapshot = { assert(d != usize(0)); d };\n    n / snapshot"), 4)
    yield ("join-proof-before",
           helper("assert(d != usize(0));\n    let num = if (n > usize(1)) "
                  "{ n } else { usize(0) };\n    num / d"), 4)
    join = ("if (n > usize(1)) { assert(d != usize(0)); unit } else { unit };\n"
            "    n / d")
    yield "join-arm-only", helper(join), "USIZE-DIVISION-NONZERO"
    yield ("join-reproved",
           helper(join.replace("    n / d", "    assert(d != usize(0));\n    n / d")), 4)
    for name, test in (("zero", "d == usize(0)"), ("weak", "d >= usize(0)")):
        yield (f"insufficient-{name}", helper(f"assert({test});\n    n / d"),
               "USIZE-DIVISION-NONZERO")
    yield ("predicate-precondition",
           helper("assert({ n / d } > usize(1));\n    n / d"), "USIZE-DIVISION-NONZERO")
    yield ("u8-assert",
           helper("assert(d != u8(0));\n    let snapshot = d;\n    n / snapshot", typ="u8"), 4)
    yield ("u8-assert-false",
           helper("assert(d != u8(0));\n    n / d", typ="u8", actual="29,0"), None)
    byte_guard = "if (d != u8(0)) { n / d } else { u8(17) }"
    yield "u8-if", helper(byte_guard, typ="u8"), 4
    yield "u8-if-zero", helper(byte_guard, typ="u8", actual="29,0"), 17
    yield ("u8-other-edge",
           helper("if (d != u8(0)) { u8(17) } else { n / d }", typ="u8"),
           "INTEGER-ARITHMETIC-PRECISION")
    yield ("u8-constant-control", helper("n / u8(6)", typ="u8"), 4)
    yield ("i32-positive",
           helper("assert(d > i32(0));\n    n / d", typ="i32", actual="-29,6"), -4)
    yield ("i32-negative",
           helper("assert(d < i32(-1));\n    n / d", typ="i32", actual="-29,-6"), 4)
    yield ("i32-nonzero-only",
           helper("assert(d != i32(0));\n    n / d", typ="i32", actual="-29,6"),
           "INTEGER-ARITHMETIC-PRECISION")
    body = "assert(d != i32(0));\n    assert(d != i32(-1));\n    n / d"
    yield "i32-two-guards", helper(body, typ="i32", actual="-29,-6"), 4
    yield "i32-min-trap", helper(body, typ="i32", actual="-2147483648,-1"), None
    yield ("i32-numerator-not-min",
           helper("assert(d != i32(0));\n    assert(n != i32(-2147483648));\n"
                  "    n / d", typ="i32", actual="-29,-1"), 29)
    yield ("i32-other-divisor",
           helper("assert(d != i32(0));\n    assert(d != i32(-1));\n    n / other",
                  typ="i32", parameters="n: i32, d: i32, other: i32", actual="-29,-6,-6"),
           "INTEGER-ARITHMETIC-PRECISION")
    yield ("i32-min-known",
           helper("i32(-2147483648) / i32(-1)", typ="i32", actual="-29,6"),
           "INTEGER-ARITHMETIC-RANGE")
    yield ("i32-min-rem",
           helper("assert(d != i32(0));\n    n % d", typ="i32", actual="-2147483648,-1"), 0)
    yield ("i64-positive",
           helper("assert( i64(1) <= d );\n    n / d", typ="i64", actual="-9000000001,3"),
           -3000000000)
    field = """struct Limits { width: usize, sibling: usize }
fn divide(n: usize, place: Limits, replacement: usize) -> usize {
    OBSERVE
    assert(place@width != usize(0));
    WRITE
    AFTER
    n / OPERAND
}
fn main() -> unit {
    let limits = Limits { width: usize(6), sibling: usize(13) };
    let observed = divide(usize(29), limits, usize(6));
    observed;
    unit
}
"""
    def with_field(*, read="", change="width", after="", operand="place@width"):
        return (field.replace("OBSERVE", read).replace(
            "WRITE", f"loan_write(place@{change}) {{ |w| replace(w, replacement); unit }};")
            .replace("AFTER", after).replace("OPERAND", operand))
    yield "field-new-version", with_field(), "USIZE-DIVISION-NONZERO"
    yield "field-new-version-reproved", with_field(after="assert(place@width != usize(0));"), 4
    yield "field-sibling", with_field(change="sibling"), 4
    yield "field-old-copy", with_field(read="let snapshot = place@width;", operand="snapshot"), 4


def main(compiler, observer, host, support, output):
    run_lib = runpy.run_path(support)
    observe = run_lib["observe_scalar_results"]
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    base = Path(output).resolve()
    base.mkdir(parents=True)
    manifest = {}
    for name, text, expected in cases():
        case = base / name
        case.mkdir()
        source = case / "source.pank"
        source.write_text(text)
        manifest[name] = {"sha256": sha256(source.read_bytes()).hexdigest(),
                          "bytes": source.stat().st_size, "prediction": expected}
    (base / "first.json").write_text(json.dumps(manifest, indent=2) + "\n")
    rows = []
    for name, _, expected in cases():
        case = base / name
        source = case / "source.pank"
        evidence = {}
        def run(label, *cmd):
            proc = subprocess.run(cmd, capture_output=True, timeout=90)
            (case / (label + ".stdout")).write_bytes(proc.stdout)
            (case / (label + ".stderr")).write_bytes(proc.stderr)
            (case / (label + ".status")).write_text(str(proc.returncode) + "\n")
            evidence[label] = {"argv": cmd, "status": proc.returncode,
                               "stdout_bytes": len(proc.stdout)}
            return proc
        check = run("check", compiler, "--check", str(source))
        result = run("emit", compiler, str(source))
        record = {"case": name, "expected": expected,
                  "check": check.returncode, "emit": result.returncode,
                  "stdout_bytes": len(result.stdout),
                  "diagnostics": re.findall(r"\[(.*?)\]", result.stderr.decode())}
        sentinel = case / "sentinel.c"
        sentinel.write_bytes(b"original output\n")
        stat = sentinel.stat()
        absent = case / "absent.c"
        named = run("named", compiler, "--emit-c17-to", str(sentinel), str(source))
        absent_run = run("absent", compiler, "--emit-c17-to", str(absent), str(source))
        now = sentinel.stat()
        record["named"] = named.returncode
        record["absent"] = absent_run.returncode
        record["no_clobber"] = (sentinel.read_bytes() == b"original output\n"
                                and stat.st_ino == now.st_ino
                                and stat.st_mtime_ns == now.st_mtime_ns
                                and not absent.exists()
                                and not list(case.glob("*.tmp.*")))
        if not check.returncode:
            owned = run("owned", observer, str(source))
            record["owned"] = owned.returncode
        if not result.returncode:
            record["named_matches"] = (sentinel.read_bytes() == result.stdout
                                        and absent.read_bytes() == result.stdout)
            variants = {"pristine": result.stdout}
            if isinstance(expected, int) and record.get("owned") == 0:
                try:
                    variants["observe"] = observe(result.stdout.decode(), owned.stdout,
                                                  {"observed": expected}).encode()
                except (AssertionError, KeyError) as err:
                    (case / "instrumentation.txt").write_text(str(err))
            record["native"] = {}
            for variant, code in variants.items():
                c_source = case / (variant + ".c")
                exe = case / (variant + ".exe")
                c_source.write_bytes(code)
                for opt in ("-O0", "-O2"):
                    flags = ("-std=c17", "-pedantic-errors", "-Wall", "-Wextra", "-Werror", opt)
                    compiled = run(variant + opt + "-build", host, *flags, str(c_source),
                                   "-o", str(exe))
                    if compiled.returncode:
                        record["native"][variant + opt] = {"build": compiled.returncode}
                        continue
                    measured = run(variant + opt + "-native", str(exe))
                    record["native"][variant + opt] = {
                        "status": measured.returncode,
                        "stderr": measured.stderr.decode(),
                        "stdout": measured.stdout.decode(),
                    }
                    exe.unlink()
        (case / "commands.json").write_text(json.dumps(evidence, indent=2) + "\n")
        rows.append(record)
        print(json.dumps(record), flush=True)
    (base / "actual.json").write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])

