"""Trial 14 own sources and runtime predictions, fixed before compiler changes."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
records = {}


def save(name, text, index, values, eligible):
    data = text.encode()
    (root / "inputs" / f"{name}.nl").write_bytes(data)
    records[name] = dict(field_index=index, expected_legal=eligible,
                         old_new_sibling=values, bytes=len(data),
                         sha256=hashlib.sha256(data).hexdigest())


for index, (selected, sibling, values) in enumerate((
    ("capacity", "retries", (39, 171, 226)),
    ("retries", "capacity", (53, 7, 199)),
)):
    old, incoming, neighbor = values
    lease = "lend" if index == 0 else "destination"
    removed = "prior" if index == 0 else "displaced"
    constructor = (f"retries: u8({neighbor}), capacity: u8({old})" if index == 0
                   else f"retries: u8({old}), capacity: u8({neighbor})")
    call = f"write_limit({lease}, requested)"
    head = f"""struct StreamWindow {{ capacity: u8, retries: u8 }}

fn write_limit(target: ref<write,u8>, next: u8) -> u8 {{
    replace(target, next)
}}

fn main() -> unit {{
    let config = StreamWindow{{{constructor}}};
    let requested = u8({incoming});
    let previous = loan_write(config@{selected}) {{ |{lease}|"""
    tail = f"""
    }};
    let current = config@{selected};
    let sibling = config@{sibling};
    let old_copy = previous;
    return unit;
}}
"""
    binding = f"\n        let {removed} = {call};\n        {removed}"
    bound = head + binding + tail
    direct = head + f" {call}" + tail
    save(f"bound-{index}", bound, index, values, True)
    save(f"call-tail-{index}", direct, index, values, True)
    if index == 0:
        replace = bound.replace(call, f"replace({lease}, requested)")
        save("replace-bound-control", replace, index, values, True)
        save("escaping-loan-binding", bound.replace(f"\n        {removed}\n", f"\n        {lease}\n"),
             index, None, False)
        save("wrong-writer-actual", bound.replace(f"let requested = u8({incoming});",
                                                 f"let requested = usize({incoming});"),
             index, None, False)

(root / "oracle.json").write_text(json.dumps(records, indent=2) + "\n")
