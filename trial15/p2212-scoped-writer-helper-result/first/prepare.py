"""Freeze Trial 15 sources and independent value oracles before edits."""
import hashlib
import json
from pathlib import Path


root = Path(__file__).resolve().parent
samples = {}


def save(name, source, index, values, expectation):
    data = source.encode()
    (root / "inputs" / f"{name}.nl").write_bytes(data)
    samples[name] = dict(field_index=index, old_new_sibling=values,
                         expected_source=expectation, bytes=len(data),
                         sha256=hashlib.sha256(data).hexdigest())


def wrapper(index, bound):
    (selected, neighbor, (old, incoming, sibling)) = (
        ("limit", "flags", (61, 143, 211)),
        ("flags", "limit", (83, 9, 174)),
    )[index]
    block = (f"\n        let displaced = update_slot(permit, desired);"
             f"\n        displaced\n    " if bound else
             " update_slot(permit, desired) ")
    source = f"""struct ChannelCell {{ limit: u8, flags: u8 }}

fn update_slot(slot: ref<write,u8>, next: u8) -> u8 {{
    replace(slot, next)
}}

fn refresh_channel() -> u8 {{
    let original = ChannelCell{{{neighbor}: u8({sibling}), {selected}: u8({old})}};
    let desired = u8({incoming});
    let prior = loan_write(original@{selected}) {{ |permit|{block}}};
    let current = original@{selected};
    let nearby = original@{neighbor};
    let result = prior;
    result
}}

fn main() -> unit {{
    let delivered = refresh_channel();
    let reported = delivered;
    return unit;
}}
"""
    return source, (old, incoming, sibling)


for field in (0, 1):
    for form in ("bound", "direct"):
        source, values = wrapper(field, form == "bound")
        save(f"helper-{form}-{field}", source, field, values, "selected")
    previous = (root.parent / "source" / "tests" / "p2208" / f"bound-{field}.nl").read_text()
    save(f"trial14-entry-{field}", previous, field, ((39, 171, 226), (53, 7, 199))[field], "selected")

source, values = wrapper(0, True)
save("escaping-loan-binding", source.replace("\n        displaced\n", "\n        permit\n"),
     0, None, "reject")
save("wrong-writer-actual", source.replace("    let desired = u8(143);", "    let desired = usize(143);"),
     0, None, "reject")
save("unrelated-equal-helper", source.replace("    let result = prior;", "    let result = u8(61);"),
     0, None, "C17 boundary")
save("unrelated-equal-loan", source.replace("\n        displaced\n", "\n        u8(61)\n"),
     0, None, "C17 boundary")
save("helper-argument-0",
     source.replace("fn refresh_channel() -> u8", "fn refresh_channel(desired: u8) -> u8")
           .replace("    let desired = u8(143);\n", "")
           .replace("    let delivered = refresh_channel();",
                    "    let incoming = u8(143);\n    let delivered = refresh_channel(incoming);"),
     0, values, "selected")

(root / "oracle.json").write_text(json.dumps(samples, indent=2) + "\n")
