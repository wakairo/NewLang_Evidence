import hashlib
import json

from freeze_first import ARRAY, CC, FIRST, RAW, ROOT, TYPE, capture


READ = ("loan_read(input) { |root| let view = array_span(root); "
        "if (index < len(view)) { read(element(view, index)) } else { u8(0) } }")
for_tests = {
    "direct-place-free": ("accept(value)", 19),
    "direct-loan-inner": ("loan_read(input) { |root| accept(value) }", 19),
    "direct-loan-outer": ("accept(loan_read(input) { |root| value })", 19),
    "direct-loan-field-value": (f"accept({READ})", 73),
    "direct-loan-derived": (READ.replace("read(element(view, index))", "accept(read(element(view, index)))"), 73),
    "direct-unregistered": (f"unknown_helper({READ})", 73),
}


def main():
    manifest = []
    for name, (body, expected) in for_tests.items():
        path = FIRST / f"{name}.nl"
        source = f"""fn accept(value: u8) -> u8 {{ value }}
fn observe(input: {TYPE}, index: usize, value: u8) -> u8 {{
    {body}
}}
fn main() -> unit {{
    let obtained = observe({ARRAY}, usize(2), u8(19));
    assert(obtained == u8({expected}));
    unit
}}
"""
        with path.open("x") as target:
            target.write(source)
        data = path.read_bytes()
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
                             oracle=expected if name != "direct-unregistered" else "P3-UNKNOWN-CALLEE",
                             check=check_run.returncode, check_diag=check_run.stderr.decode().splitlines()[:1],
                             c17=result.returncode, c17_bytes=len(result.stdout),
                             c17_diag=result.stderr.decode().splitlines()[:1], native=native))
        print(name, check_run.returncode, result.returncode, native, flush=True)
    (RAW / "calls-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
