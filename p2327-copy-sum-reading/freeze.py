from hashlib import sha256
import json
from pathlib import Path

root = Path("../first")
spec = Path("docs/reference/NewLang_v0_spec.md").read_text()
code = spec.split("### source 契約例\n", 1)[1].split("```newlang\n", 1)[1].split("```", 1)[0]
assert code.startswith("struct Sample { count: u8 }\n")
entry = """
fn main() -> unit {
    let observed = process(sample(u8(2)));
    assert(observed == u8(2));
    unit
}
"""
cases = {
    "reading-original": code,
    "reading-entry": code + entry,
    "reading-observed": code + """
struct Trace { before: u8, old_tag: u8, old_value: u8, current: u8 }

fn sequence(value: Reading) -> Trace {
    let previous = loan_write(value) { |parent|
        match parent {
            Cached(payload) => { let seen = read(payload); seen@count },
            Empty => { u8(0) },
            Ready(payload) => {
                let old = replace(payload, Sample { count: u8(3) });
                old@count
            },
        }
    };
    let displaced = loan_write(value) { |parent|
        replace(parent, Reading::Ready(Sample { count: u8(4) }))
    };
    let old_tag = match displaced {
        Empty => { u8(1) },
        Ready(_) => { u8(2) },
        Cached(_) => { u8(3) },
    };
    let old_value = match displaced {
        Empty => { u8(0) },
        Ready(payload) => { payload@count },
        Cached(payload) => { payload@count },
    };
    let current = loan_read(value) { |parent|
        match parent {
            Ready(payload) => { let seen = read(payload); seen@count },
            Empty => { u8(0) },
            Cached(payload) => { let seen = read(payload); seen@count },
        }
    };
    Trace { before: previous, old_tag: old_tag, old_value: old_value, current: current }
}

fn main() -> unit {
    let original = sample(u8(2));
    let a = sequence(original);
    let held = match original {
        Ready(payload) => { payload@count },
        Cached(payload) => { payload@count },
        Empty => { u8(0) },
    };
    let b = sequence(Reading::Cached(Sample { count: u8(7) }));
    let c = sequence(Reading::Empty);
    let aa = a@before;
    let ab = a@old_tag;
    let ac = a@old_value;
    let ad = a@current;
    let ba = b@before;
    let bb = b@old_tag;
    let bc = b@old_value;
    let bd = b@current;
    let ca = c@before;
    let cb = c@old_tag;
    let cc = c@old_value;
    let cd = c@current;
    assert(aa == u8(2));
    assert(ab == u8(2));
    assert(ac == u8(3));
    assert(ad == u8(4));
    assert(held == u8(2));
    assert(ba == u8(7));
    assert(bb == u8(3));
    assert(bc == u8(7));
    assert(bd == u8(4));
    assert(ca == u8(0));
    assert(cb == u8(1));
    assert(cc == u8(0));
    assert(cd == u8(4));
    unit
}
""",
    "nested-product-transport": """sum Forecast { Missing, Direct(Packet), Saved(Packet) }
struct ByteAndSize { octet: u8, count: usize }
struct Packet { values: ByteAndSize, marker: u8 }

fn echo(value: Forecast) -> Forecast {
    let copied = value;
    copied
}

fn route(value: Forecast) -> Result<Packet, Packet> {
    match value {
        Saved(packet) => { Result<Packet, Packet>::Err(packet) },
        Direct(packet) => { Result<Packet, Packet>::Ok(packet) },
        Missing => { Result<Packet, Packet>::Err(Packet { values: ByteAndSize { octet: u8(2), count: usize(70) }, marker: u8(3) }) },
    }
}

fn convert(value: Result<Packet, Packet>) -> Option<Packet> {
    match value {
        Ok(packet) => { Option<Packet>::Some(packet) },
        Err(_) => { Option<Packet>::None },
    }
}

fn decoded(packet: Packet) -> usize {
    let fields = packet@values;
    fields@count
}

fn inspect(value: Option<Packet>) -> usize {
    match value {
        Some(packet) => { decoded(packet) },
        None => { usize(13) },
    }
}

fn main() -> unit {
    let packet = Packet { values: ByteAndSize { octet: u8(11), count: usize(513) }, marker: u8(17) };
    let present = inspect(convert(route(echo(Forecast::Direct(packet)))));
    let saved = inspect(convert(route(echo(Forecast::Saved(packet)))));
    let absent = inspect(convert(route(Forecast::Missing)));
    let reused = decoded(packet);
    let marker = packet@marker;
    assert(present == usize(513));
    assert(saved == usize(13));
    assert(absent == usize(13));
    assert(reused == usize(513));
    assert(marker == u8(17));
    unit
}
""",
    "ref-payload": "sum Invalid { Held(ref<read,u8>) }\n",
    "cycle": "sum Cycle { Held(Option<Cycle>) }\n",
    "product-sum-member": "struct Invalid { wrapped: Option<u8> }\n",
    "nominal-actual": """struct Sample { count: u8 }
struct Different { count: u8 }
fn accept(input: Option<Sample>) -> unit { input; unit }
fn main() -> unit {
    accept(Option<Different>::Some(Different { count: u8(2) }));
    unit
}
""",
}
small = "struct Item { data: u8 }\nsum Bundle { Held(Item) }\n"
start = small + "fn main() -> unit {\n    let source = Bundle::Held(Item { data: u8(1) });\n"
cases.update({
    "read-mode": start + """    let old = loan_read(source) { |live|
        match live { Held(payload) => { replace(payload, Item { data: u8(2) }) }, }
    };
    unit
}
""",
    "invalidating-live-child": start + """    loan_write(source) { |live|
        match live {
            Held(payload) => {
                let old = replace(live, Bundle::Held(Item { data: u8(2) }));
                let leaked = read(payload);
                unit
            },
        }
    };
    unit
}
""",
    "escape-payload": start + """    let escaped = loan_read(source) { |live|
        match live { Held(payload) => { payload }, }
    };
    let stale = read(escaped);
    unit
}
""",
})
for name, value in cases.items():
    (root / (name + ".nl")).write_bytes(value.encode())
oracle = {
  "reading-original": {"spec": "§26.1 first fenced newlang, byte exact", "check": 0, "entry": False},
  "reading-entry": {"check": 0, "native": 2, "entry_append": True},
  "reading-observed": {"ready": [2, 2, 3, 4], "cached": [7, 3, 7, 4],
                       "empty": [0, 1, 0, 4], "source_unchanged": 2},
  "nested-product-transport": {"native": [513, 13, 13, 513, 17]},
  "ref-payload": "ineligible ref payload",
  "cycle": "by-value containment cycle",
  "product-sum-member": "deferred ordinary product sum member",
  "nominal-actual": "distinct nominal type",
  "read-mode": "write access required",
  "invalidating-live-child": "cannot invalidate a live payload occurrence",
  "escape-payload": "payload capability cannot leave the arm/loan scope",
}
(root / "oracle.json").write_text(json.dumps(oracle, indent=2) + "\n")
(root / "inputs.sha256").write_text("".join(
    f"{sha256(file.read_bytes()).hexdigest()}  {file.name}\n"
    for file in sorted(root.iterdir()) if file.name != "inputs.sha256"))
