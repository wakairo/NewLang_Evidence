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


def scalar(body, *, typ="u8", value=254, formals=None, actuals=None):
    formals = formals or f"x: {typ}"
    actuals = actuals or f"{typ}({value})"
    return f"""fn compute({formals}) -> {typ} {{
    {body}
}}
fn main() -> unit {{
    let observed = compute({actuals});
    observed;
    unit
}}
"""


def cases():
    body = "assert(x <= u8(254));\n    let copy = x;\n    copy + u8(1)"
    yield "u8-copy-bound", scalar(body), 255
    yield "u8-bound-trap", scalar(body, value=255), None
    yield ("u8-weak-bound", scalar(body.replace("<= u8(254)", "<= u8(255)")),
           "INTEGER-ARITHMETIC-PRECISION")
    yield ("u8-other-value",
           scalar(body.replace("let copy = x", "let copy = other"),
                  formals="x: u8, other: u8", actuals="u8(254), u8(254)"),
           "INTEGER-ARITHMETIC-PRECISION")
    yield ("u8-commuted-addend",
           scalar(body.replace("copy + u8(1)", "u8(1) + copy")), 255)
    yield ("u8-false-edge",
           scalar("if (x > u8(254)) { u8(7) } else { x + u8(1) }", value=254),
           255)
    yield ("u8-false-edge-fallback",
           scalar("if (x > u8(254)) { u8(7) } else { x + u8(1) }", value=255),
           7)
    yield ("u16-bound",
           scalar("assert(u16(65531) > x);\n    u16(5) + x", typ="u16", value=65530),
           65535)
    yield ("usize-bound",
           scalar("assert(x < usize(1024));\n    let copy = x;\n    copy + usize(7)",
                  typ="usize", value=1023), 1030)
    yield ("i64-upper",
           scalar("assert(x <= i64(9223372036854775806));\n    x + i64(1)",
                  typ="i64", value=9223372036854775806), 9223372036854775807)
    yield ("i64-upper-trap",
           scalar("assert(x <= i64(9223372036854775806));\n    x + i64(1)",
                  typ="i64", value=9223372036854775807), None)
    yield ("i32-lower",
           scalar("assert(x >= i32(-2147483647));\n    x + i32(-1)",
                  typ="i32", value=-2147483647), -2147483648)
    field = """struct Pair { value: u8, sibling: u8 }
fn compute(pair: Pair, fresh: u8) -> u8 {
    assert(pair@value <= u8(254));
    loan_write(pair@TARGET) { |slot| replace(slot, fresh); unit };
    AFTER
    pair@value + u8(1)
}
fn main() -> unit {
    let pair = Pair { value: u8(254), sibling: u8(12) };
    let observed = compute(pair, u8(254));
    observed; unit
}
"""
    yield ("field-expired", field.replace("TARGET", "value").replace("AFTER", ""),
           "INTEGER-ARITHMETIC-PRECISION")
    yield ("field-reproved",
           field.replace("TARGET", "value").replace("AFTER",
                                                    "assert(pair@value <= u8(254));"), 255)
    yield ("field-sibling", field.replace("TARGET", "sibling").replace("AFTER", ""), 255)

    live = "if (take) { assert(d != usize(0)); unit } else { return usize(17); };\n    n / d"
    other = "if (take) { return usize(17); } else { assert(d != usize(0)); unit };\n    n / d"
    def selected(body, *, take=True, divisor=6):
        truth = "usize(1) == usize(1)" if take else "usize(1) == usize(0)"
        return scalar(body, typ="usize", formals="n: usize, d: usize, take: bool",
                      actuals=f"usize(29), usize({divisor}), {truth}")
    yield "sole-left", selected(live), 4
    yield "sole-right", selected(other, take=False), 4
    yield "sole-return", selected(live, take=False, divisor=0), 17
    yield "sole-assert-trap", selected(live, divisor=0), None
    yield ("sole-wrong-branch",
           selected("if (take) { unit } else { assert(d != usize(0)); return usize(17); };\n"
                    "    n / d"), "USIZE-DIVISION-NONZERO")
    yield ("sole-bound-add",
           scalar("if (take) { assert(x < u8(255)); unit } else { return u8(17); };\n"
                  "    x + u8(1)", formals="x: u8, take: bool",
                  actuals="u8(254), usize(1) == usize(1)"), 255)

    conjunction = "assert(x < u8(255) && { x + u8(1) } == u8(255));\n    x"
    yield "and-reached-bounded", scalar(conjunction), 254
    yield "and-skips-overflow", scalar(conjunction, value=255), None
    yield "and-reaches-false", scalar(conjunction, value=253), None
    yield ("and-possible-overflow", scalar(conjunction.replace("x <", "x <="), value=255),
           "INTEGER-ARITHMETIC-PRECISION")
    disjunction = "if (x >= u8(255) || { x + u8(1) } == u8(255)) { u8(1) } else { u8(0) }"
    yield "or-skips-overflow", scalar(disjunction, value=255), 1
    yield "or-reached-bounded", scalar(disjunction), 1
    yield "or-reached-false", scalar(disjunction, value=253), 0
    yield ("or-possible-overflow", scalar(disjunction.replace("x >=", "x <"), value=255),
           "INTEGER-ARITHMETIC-PRECISION")
    yield ("or-static-overflow",
           scalar("assert(u8(1) == u8(1) || { i64(9223372036854775807) + i64(1) } == i64(0));\n"
                  "    x"), 254)
    yield ("and-static-multiply",
           scalar("assert(u8(1) == u8(0) && { i64(9223372036854775807) * i64(2) } == i64(0));\n"
                  "    x"), None)
    yield ("or-static-subtract",
           scalar("assert(u8(1) == u8(1) || { i64(-9223372036854775808) - i64(1) } == i64(0));\n"
                  "    x"), 254)
    yield ("or-possibly-reached-overflow",
           scalar("assert(x == u8(0) || { i64(9223372036854775807) + i64(1) } == i64(0));\n"
                  "    x"), "INTEGER-ARITHMETIC-RANGE")
    yield ("static-type-error",
           scalar("assert(u8(1) == u8(1) || { x + u16(1) } == u8(0));\n    x"),
           "INTEGER-OPERAND-TYPE")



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
            owned = run("owned", observer, "--names-only", str(source))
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

