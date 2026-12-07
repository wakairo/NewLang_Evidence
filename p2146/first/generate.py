from pathlib import Path


def specimen(index, caller_copy=False, formal_copy=False):
    fields = ("limit: u8, stamp: u8", "stamp: u8, limit: u8")[index]
    old, new, sibling = ((46, 179, 233), (91, 0, 219))[index]
    formal_setup = "    let target = slot;\n" if formal_copy else ""
    designator = "target" if formal_copy else "slot"
    caller_setup = "        let access = permit;\n" if caller_copy else ""
    actual = "access" if caller_copy else "permit"
    return f"""struct Gauge {{ {fields} }}

fn tune(slot: ref<write,u8>, value: u8) -> u8 {{
{formal_setup}    let displaced = replace({designator}, value);
    displaced
}}

fn main() -> unit {{
    let gauge = Gauge{{stamp: u8({sibling}), limit: u8({old})}};
    let request = u8({new});
    let previous = loan_write(gauge@limit) {{ |permit|
{caller_setup}        tune({actual}, request)
    }};
    let current = gauge@limit;
    let sibling = gauge@stamp;
    let previous_copy = previous;
    return unit;
}}
"""


here = Path(__file__).resolve().parent
for index in (0, 1):
    for name, caller, formal in (
        ("direct", False, False),
        ("caller-copy", True, False),
        ("formal-copy", False, True),
        ("both-copy", True, True),
    ):
        (here / f"{name}-{index}.nl").write_text(specimen(index, caller, formal))

same = specimen(0, caller_copy=True)
(here / "read-only-copy.nl").write_text(same.replace("loan_write(", "loan_read("))
escaping = same.replace("tune(access, request)", "access").replace(
    "    let current =", "    let escaped = tune(previous, request);\n    let current ="
).replace("let previous_copy = previous;", "let previous_copy = escaped;")
(here / "scope-escape.nl").write_text(escaping)
