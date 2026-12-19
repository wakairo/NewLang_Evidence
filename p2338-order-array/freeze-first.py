from hashlib import sha256
import json
from pathlib import Path
import re

root = Path(__file__).resolve().parent
out = root / "first"
proposal = json.loads((root / "raw/proposal.json").read_text())["body"]
block, = re.findall(r"```text\n(.*?)\n```", proposal, re.S)

def source(name, text):
    (out / (name + ".nl")).write_text(text.strip() + "\n")

for name, block in zip(("proposal-branch", "proposal-u32-loop", "proposal-usize-loop",
                        "proposal-widened-loop", "proposal-constant"), block.split("\n\n"),
                       strict=True):
    source(name, block)

source("branch-u32", """
fn advance(i: u32, n: u32) -> u32 { if (i < n) { i + u32(1) } else { i } }
fn main() -> unit {
    let stepped = advance(u32(4294967294), u32(4294967295));
    let same = advance(u32(4294967295), u32(4294967295));
    assert(stepped == u32(4294967295));
    assert(same == u32(4294967295));
    unit
}
""")
for kind in ("u32", "usize", "u8", "i32"):
    source("loop-" + kind, f"""
fn count(n: {kind}) -> {kind} {{
    loop (i = {kind}(0)) {{
        if (i < n) {{ continue(i + {kind}(1)); }} else {{ break i; }}
    }}
}}
fn main() -> unit {{
    let none = count({kind}(0));
    let five = count({kind}(5));
    assert(none == {kind}(0));
    assert(five == {kind}(5));
    unit
}}
""")
source("widened-loop", """
fn count(n: u8) -> u32 {
    loop (i = u32(0)) {
        if (i < u32(n)) { continue(i + u32(1)); } else { break i; }
    }
}
fn main() -> unit {
    let none = count(u8(0));
    let full = count(u8(255));
    assert(none == u32(0));
    assert(full == u32(255));
    unit
}
""")
source("copy-reversed", """
fn advance(i: i32, n: i32) -> i32 {
    let saved = i;
    let limit = n;
    if (limit > saved) { i + i32(1) } else { i }
}
fn main() -> unit {
    let next = advance(i32(-3), i32(-1));
    let same = advance(i32(2147483647), i32(2147483647));
    assert(next == i32(-2));
    assert(same == i32(2147483647));
    unit
}
""")
source("checked-distance", """
fn remaining(start: usize, limit: usize) -> usize {
    if (start <= limit) { limit - start } else { usize(0) }
}
fn main() -> unit {
    let room = remaining(usize(2), usize(7));
    let at = remaining(usize(7), usize(7));
    let beyond = remaining(usize(8), usize(7));
    assert(room == usize(5));
    assert(at == usize(0));
    assert(beyond == usize(0));
    unit
}
""")
source("early-return", """
fn count(n: u32, stop: u32) -> u32 {
    loop (i = u32(0)) {
        if (i == stop) { return i; }
        else {
            if (i < n) { continue(i + u32(1)); } else { break i; }
        }
    }
}
fn main() -> unit {
    let early = count(u32(6), u32(3));
    let normal = count(u32(6), u32(9));
    assert(early == u32(3));
    assert(normal == u32(6));
    unit
}
""")
negatives = {
    "inclusive-overflow": "fn bad(i: u32, n: u32) -> u32 { if (i <= n) { i + u32(1) } else { i } }",
    "equals-overflow": "fn bad(i: u32, n: u32) -> u32 { if (i == n) { i + u32(1) } else { i } }",
    "other-value": "fn bad(i: u32, n: u32, j: u32) -> u32 { if (i < n) { j + u32(1) } else { j } }",
    "false-edge": "fn bad(i: u32, n: u32) -> u32 { if (i < n) { i } else { i + u32(1) } }",
    "foreign-upper": "fn bad(i: usize, n: usize, other: usize) -> usize { if (i <= n) { other - i } else { usize(0) } }",
    "signed-distance": "fn bad(i: i32, n: i32) -> i32 { if (i <= n) { n - i } else { i32(0) } }",
    "no-guard": "fn bad(i: u32) -> u32 { i + u32(1) }",
    "after-join": "fn bad(i: u32, n: u32) -> u32 { if (i < n) { unit } else { unit }; i + u32(1) }",
    "mutated": """
fn bad(i: u32, n: u32, fresh: u32) -> u32 {
    let local = i;
    if (local < n) {
        loan_write(local) { |target| store(target, fresh) };
        local + u32(1)
    } else { local }
}""",
}
for name, body in negatives.items():
    source(name, body.strip() + "\nfn main() -> unit { unit }")
source("legacy-array4", (root / "source/tests/p2050/present.nl").read_text())
source("array4-copy", """
fn main() -> unit {
    let a = Array<Option<u8>,4>{
        Option<u8>::Some(u8(17)), Option<u8>::None,
        Option<u8>::Some(u8(61)), Option<u8>::None
    };
    let b = a;
    b;
    unit
}
""")
source("array4-span", """
fn main() -> unit {
    let a = Array<Option<u8>,4>{
        Option<u8>::Some(u8(17)), Option<u8>::None,
        Option<u8>::Some(u8(61)), Option<u8>::None
    };
    let size = loan_read(a) { |origin| len(array_span(origin)) };
    assert(size == usize(4));
    unit
}
""")
source("array-u8-2", """
fn transport(input: Array<u8,2>) -> Array<u8,2> { input }
fn main() -> unit {
    let original = Array<u8,2>{u8(72), u8(203)};
    let caller = transport(original);
    let picked = loan_read(caller) { |origin|
        let window = array_span(origin);
        let index = usize(1);
        if (index < len(window)) { read(element(window, index)) } else { u8(0) }
    };
    assert(picked == u8(203));
    unit
}
""")
source("array-empty", """
fn main() -> unit {
    let empty = Array<bool,0>{};
    let size = loan_read(empty) { |root| len(array_span(root)) };
    assert(size == usize(0));
    unit
}
""")
source("array-oob", """
fn main() -> unit {
    let empty = Array<u8,0>{};
    let bad = loan_read(empty) { |root| read(element(array_span(root), usize(0))) };
    bad;
    unit
}
""")
oracle = {
    "positives": {
        "branch-u32": [4294967295, 4294967295],
        "loop-u32": [0,5], "loop-usize": [0,5], "loop-u8": [0,5], "loop-i32": [0,5],
        "widened-loop": [0,255], "copy-reversed": [-2,2147483647],
        "checked-distance": [5,0,0], "early-return": [3,6],
    },
    "fail_closed": sorted(negatives),
    "selected_08": {"legacy-array4": "preserve existing observed layers"},
    "array_preparation_07": {
        "array4-copy": "fresh whole Copy",
        "array4-span": 4,
        "array-u8-2": 203,
        "array-empty": 0,
        "array-oob": "no current element; reject before output",
    },
}
(out/"oracle.json").write_text(json.dumps(oracle,indent=2)+"\n")
(out/"inputs.sha256").write_text("".join(
    f"{sha256(p.read_bytes()).hexdigest()}  {p.name}\n"
    for p in sorted([*out.glob("*.nl"),out/"oracle.json"])
))
