from hashlib import sha256
from pathlib import Path
import json
import re

root = Path(__file__).resolve().parent
first = root / "first"
def write(name, source):
    if not name.startswith("proposal-"):
        source = re.sub(r"\bif ([^(\n][^\n{]*?) \{", r"if (\1) {", source)
    (first / (name + ".nl")).write_text(source.strip() + "\n", encoding="utf-8")

proposal = (root / "raw" / "proposal.md").read_text()
snippets = re.search(r"```text\n(.*?)```", proposal, re.S)[1].strip().split("\n\n")
for name, snippet in zip(("proposal-u32-loop", "proposal-usize-break",
                          "proposal-expand", "proposal-bool", "proposal-deferred"),
                         snippets, strict=True):
    write(name, snippet)
for integer in ("u8", "u16", "u32", "u64", "i8", "i16", "i32", "i64", "usize"):
    write("loop-"+integer, f"""
fn main() -> unit {{
    let out = loop (i = {integer}(0)) {{
        if i < {integer}(3) {{
            continue(i + {integer}(1));
        }} else {{
            break i;
        }}
    }};
    assert(out == {integer}(3));
    unit
}}
""")
write("signed-decrease", """
fn descend(start: i64) -> i64 {
    loop (i = start) {
        if i > i64(-3) {
            continue(i - i64(1));
        } else {
            break i;
        }
    }
}
fn main() -> unit {
    assert(descend(i64(3)) == i64(-3));
    assert(descend(i64(-5)) == i64(-5));
    unit
}
""")
write("two-carries", """
fn main() -> unit {
    let out = loop (i = u8(0), prev = i16(-1)) {
        if i < u8(2) {
            continue(i + u8(1), i16(i));
        } else {
            if i < u8(5) {
                continue(i + u8(2), i16(i));
            } else {
                break prev;
            }
        }
    };
    assert(out == i16(4));
    unit
}
""")
write("return-and-break", """
fn count(stop: u16) -> u16 {
    loop (i = u16(0)) {
        if i == stop {
            return i;
        } else {
            if i < u16(3) {
                continue(i + u16(1));
            } else {
                break i;
            }
        }
    }
}
fn main() -> unit {
    assert(count(u16(1)) == u16(1));
    assert(count(u16(5)) == u16(3));
    unit
}
""")
write("expand", """
fn g(n: u8) -> u32 { u32(n) + u32(1) }
fn signed(n: i8) -> i32 {
    let wide = i32(n);
    let copied = wide;
    copied - i32(5)
}
fn guarded(a: u16) -> u32 {
    if a < u16(90) {
        let same = a;
        let wide = u32(same);
        wide + u32(4294967206)
    } else {
        u32(0)
    }
}
fn main() -> unit {
    assert(g(u8(255)) == u32(256));
    assert(signed(i8(-128)) == i32(-133));
    assert(signed(i8(127)) == i32(122));
    assert(guarded(u16(89)) == u32(4294967295));
    assert(guarded(u16(90)) == u32(0));
    unit
}
""")
write("combined", """
struct Batch { count: u8, cursor: u32 }
sum Outcome { Accepted(Batch), TooMany(u8) }

fn advance(count: u8) -> Outcome {
    if count > u8(4) {
        Outcome::TooMany(count)
    } else {
        let requested = u32(count);
        let scanned = loop (i = u32(0)) {
            if i == requested {
                break i;
            } else {
                if i < u32(4) {
                    continue(i + u32(1));
                } else {
                    break i;
                }
            }
        };
        Outcome::Accepted(Batch { count: count, cursor: scanned })
    }
}
fn verify(outcome: Outcome, request: u8, expected: u32) -> unit {
    match outcome {
        Accepted(batch) => {
            assert(batch@count == request);
            assert(batch@cursor == expected);
            unit
        },
        TooMany(actual) => {
            assert(actual == request);
            assert(expected == u32(99));
            unit
        },
    }
}
fn main() -> unit {
    verify(advance(u8(0)), u8(0), u32(0));
    verify(advance(u8(4)), u8(4), u32(4));
    verify(advance(u8(5)), u8(5), u32(99));
    unit
}
""")
write("overflow-loop", """
fn main() -> unit {
    let out = loop (i = u8(0)) {
        if i <= u8(255) {
            continue(i + u8(1));
        } else {
            break i;
        }
    };
    assert(out == u8(255));
    unit
}
""")
write("wrong-continue", """
fn main() -> unit {
    loop (i = u16(0)) {
        if i < u16(3) {
            continue(u32(1));
        } else {
            break unit;
        }
    };
    unit
}
""")
write("fallthrough", """
fn main() -> unit {
    loop (i = i32(0)) { unit };
    unit
}
""")
write("wrong-break", """
fn main() -> unit {
    let out = loop (i = i32(0)) {
        if i < i32(1) { break i; } else { break i64(2); }
    };
    unit
}
""")
write("wrong-guard-expand", """
fn test(a: u16, b: u16) -> u32 {
    if a < u16(90) { u32(b) + u32(4294967206) } else { u32(0) }
}
fn main() -> unit { unit }
""")
write("changed-expand", """
fn test(a: u16, b: u16) -> u32 {
    let item = a;
    if item < u16(90) {
        loan_write(item) { |target| store(target, b) };
        u32(item) + u32(4294967206)
    } else { u32(0) }
}
fn main() -> unit { unit }
""")
write("out-of-range-expand", """
fn test(a: i8) -> u32 { u32(a) }
fn main() -> unit { unit }
""")
oracle = {
    "loops": {"representatives_across_ordinary_integer_types": 3,
              "signed-decrease": [-3, -5], "two-carries": 4,
              "return-and-break": [1, 3]},
    "expand": [256, -133, 122, 4294967295, 0],
    "combined": ["Accepted(0,0)", "Accepted(4,4)", "TooMany(5)"],
    "proposal-deferred": "source rejection with diagnostic identifying §16.4 Deferred sum member",
    "proposal-bool": "source rejection for undefined true",
    "negative": ["overflow-loop", "wrong-continue", "fallthrough", "wrong-break",
                 "wrong-guard-expand", "changed-expand", "out-of-range-expand"],
}
(first / "oracle.json").write_text(json.dumps(oracle, indent=2) + "\n")
manifest = [*first.glob("*.nl"), first / "oracle.json"]
(first / "inputs.sha256").write_text("".join(
    f"{sha256(item.read_bytes()).hexdigest()}  {item.name}\n" for item in sorted(manifest)))
