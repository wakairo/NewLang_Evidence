from pathlib import Path
from shutil import which
import runpy

base = Path(__file__).resolve().parent
original = (base.parent / "cases/weaker-than-entry.pank").read_text()
support = runpy.run_path("tests/p2297/run.py")
wide = original.replace("cursor = usize(8)", "cursor = usize(18446744073709551615)").replace(
    "cursor - usize(2)", "cursor - usize(18446744073709551613)").replace(
    "continue(usize(3),", "continue(usize(18446744073709551614),")
bounded = original.replace("step = usize(0)", "step = usize(0), amount = usize(4)").replace(
    "let distance = cursor - usize(2);", "assert(amount <= usize(4));\n        let distance = cursor - amount;"
).replace("continue(usize(3), usize(1))", "continue(usize(4), usize(1), usize(4))").replace(
    "observed == usize(1)", "observed == usize(0)")
programs = {
    "native-usize-top": (wide, 1),
    "native-usize-top-invalid-continue": (
        wide.replace("continue(usize(18446744073709551614),", "continue(usize(18446744073709551612),"),
        b"P14-CONTINUE-RANGE",
    ),
    "rhs-upper-bound-three-carries": (bounded, 0),
    "rhs-upper-bound-invalid-continue": (
        bounded.replace("continue(usize(4),", "continue(usize(3),"),
        b"P14-CONTINUE-RANGE",
    ),
}
cc = which("gcc")
compiler = Path("../build/newlangc").resolve()
observer = Path("../build/p2227_observe").resolve()
for name, (script, expected) in programs.items():
    source = base / "sources" / f"{name}.pank"
    source.write_text(script)
    raw = base / name
    raw.mkdir()
    if isinstance(expected, bytes):
        support["SUPPORT"]["check_refusal"](raw, compiler, source, expected)
        print(f"{name}: refused {expected.decode()}, no output, old target retained")
    else:
        support["accept"](raw, source, compiler, observer, cc, "none", expected, 2, 1)
        print(f"{name}: strict C17 O0/O2 native, observed={expected}, evaluations=2")
