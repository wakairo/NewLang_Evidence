from pathlib import Path
from hashlib import sha256
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "source/tests/p2287"))
from cases import convert, loop

def pair(rows, name, render, expression, target, expected):
    rows[name + "-direct"] = (render(f"{target}({expression})"), expected)
    rows[name + "-bound"] = (render(f"let staged = {expression}; let saved = staged; {target}(saved)"), expected)

cases = {}
for name, width, arg, limit, out, early in (
    ("usize-u8", "usize", 254, 254, "u8", False),
    ("usize-u16", "usize", 65534, 65534, "u16", False),
    ("u32-u16", "u32", 65534, 65534, "u16", False),
    ("early-taken", "usize", 65535, 65534, "u16", True),
    ("early-normal", "usize", 65534, 65534, "u16", True),
    ("weak-upper", "usize", 65535, 65535, "u16", True),
):
    guard = (f"if (n > {width}({limit})) {{ return {out}(187); }} else {{ unit }};"
             if early else f"assert(n <= {width}({limit}));")
    expect = "拒否" if name == "weak-upper" else (187 if early and arg > limit else arg + 1)
    pair(cases, name, lambda f: convert(f"n: {width}", out, guard + "\n" + f,
                                       f"{width}({arg})"), f"n + {width}(1)", out, expect)

pair(cases, "signed-sub",
     lambda f: convert("n: i16", "i8", "assert(i16(-127) <= n && n <= i16(128));\n" + f,
                       "i16(-127)"),
     "n - i16(1)", "i8", -128)
pair(cases, "signed-to-unsigned",
     lambda f: convert("n: i16", "u8", "assert(i16(0) <= n && n <= i16(254));\n" + f,
                       "i16(254)"),
     "n + i16(1)", "u8", 255)
pair(cases, "other-value",
     lambda f: convert("n: usize, other: usize", "u16",
                       "assert(n <= usize(65534)); assert(other <= usize(65535));\n" + f,
                       "usize(4), usize(65535)"),
     "other + usize(1)", "u16", "拒否")
pair(cases, "loop",
     lambda f: loop("if (phase <= usize(254)) { let octet = { " + f +
                    " }; break usize(octet); } else { continue(usize(254), other); }",
                    "phase = usize(255), other = usize(9)"),
     "phase + usize(1)", "u8", 255)
cases["stale-field"] = ("""struct Limits { width: usize, sibling: usize }
fn convert_width(place: Limits, incoming: usize) -> u16 {
    assert(place@width <= usize(65535));
    loan_write(place@width) { |target| replace(target, incoming); unit };
    let snapshot = place@width;
    u16(snapshot)
}
fn main() -> unit {
    let original = Limits { width: usize(4), sibling: usize(13) };
    let observed = convert_width(original, usize(65536));
    observed; unit
}
""", "拒否")
cases["saved-field"] = (cases["stale-field"][0].replace(
    "    assert(place@width", "    let saved = place@width;\n    assert(saved"
).replace("let snapshot = place@width;", "let snapshot = saved;"), 4)
cases["short-circuit-skip"] = ("""fn narrow(x: u16) -> u8 {
    if (x <= u16(255) && u8(x) == u8(42)) { u8(1) } else { u8(0) }
}
fn main() -> unit {
    let observed = narrow(u16(256));
    observed; unit
}
""", 0)
cases["short-circuit-evaluate"] = (cases["short-circuit-skip"][0].replace("narrow(u16(256))", "narrow(u16(42))"), 1)
cases["short-circuit-wrong-edge"] = (cases["short-circuit-skip"][0].replace("&&", "||"), "拒否")
cases["known-outside"] = ("fn main() -> unit { let n = usize(256); u8(n); unit }\n", "拒否")

root = Path(__file__).resolve().parent
for name, (source, _) in cases.items():
    (root / (name + ".pank")).write_bytes(source.encode())
(root / "oracle.json").write_text(json.dumps({
    name: {"bytes": len(s.encode()), "sha256": sha256(s.encode()).hexdigest(), "expected": expect}
    for name, (s, expect) in cases.items()
}, ensure_ascii=False, indent=2) + "\n")
