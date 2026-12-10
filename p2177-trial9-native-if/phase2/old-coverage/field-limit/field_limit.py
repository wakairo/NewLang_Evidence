"""Exercise the existing field resource bound through checked IF lowering."""
import hashlib
from pathlib import Path
import runpy
import subprocess
import sys


compiler, base, clang = map(Path, sys.argv[1:])
path = Path(__file__).resolve().parent
support = runpy.run_path("tests/p2177/run.py")


def fixture(fields):
    members = [("mode", "u8", 41)] + [
        (f"field{i}", "usize" if i % 2 else "u8", 50 + i) for i in range(1, fields)
    ]
    declaration = ", ".join(f"{name}: {kind}" for name, kind, _ in members)
    initial = ", ".join(f"{name}: {kind}({value})" for name, kind, value in reversed(members))
    source = f"""struct Frame {{ {declaration} }}
struct Receipt {{ old: u8, frame: Frame }}
fn examine(take: bool) -> Receipt {{
    let frame = Frame {{ {initial} }};
    let old = if (take) {{
        loan_write(frame@mode) {{ |writer| replace(writer, u8(143)) }}
    }} else {{ frame@mode }};
    Receipt {{ old: old, frame: frame }}
}}
fn main() -> unit {{
    let yes = examine(usize(1) < usize(2));
    let no = examine(usize(2) < usize(1));
    yes; no; unit
}}
"""
    return source, {
        "yes.f0": 41, "yes.f1.f0": 143, "no.f0": 41, "no.f1.f0": 41,
        **{f"{which}.f1.f{i}": value for i, (_, _, value) in enumerate(members) if i
           for which in ("yes", "no")},
    }


source, expected = fixture(16)
for host in ("gcc", str(clang)):
    folder = path / Path(host).name
    support["positive"](folder, compiler, host, "none", source, 1, 0, expected)
    print("16 fields with both branches and all surviving fields PASS", host, flush=True)
    flags = [host, "-std=c17", "-pedantic-errors", "-Wall", "-Wextra", "-Werror"]
    wrong_layout = subprocess.run([*flags, "-fpack-struct=1", "-fsyntax-only", folder / "plain.c"],
                                  capture_output=True, timeout=30)
    assert wrong_layout.returncode != 0 and b"NewLang nominal target layout" in wrong_layout.stderr
    (folder / "wrong-layout.stderr").write_bytes(wrong_layout.stderr)

bad, _ = fixture(17)
source_path = path / "above-bound.nl"
source_path.write_text(bad)
for label, cli in (("base", base), ("current", compiler)):
    result = subprocess.run([cli, "--check", source_path], capture_output=True)
    (path / f"{label}.above-bound.stderr").write_bytes(result.stderr)
    assert result.returncode == 3 and not result.stdout, result
    marker = result.stderr.split(b"]: ", 1)[0].rsplit(b"[", 1)[-1]
    support["rejection"](path / f"above-bound-{label}", cli, bad, 3, marker)
    print("17 fields CHECK 3 and no-clobber", marker.decode(), label, flush=True)
print("Source SHA-256:", hashlib.sha256(source.encode()).hexdigest(),
      hashlib.sha256(bad.encode()).hexdigest())
