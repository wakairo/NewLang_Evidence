from pathlib import Path

root = Path("/workspace/scratch/p2412/first")


def contrast(name, declaration, functions, body, uses):
    (root / (name + "-direct.nl")).write_text(declaration + body)
    for from_expr, to_expr in uses:
        assert from_expr in body, from_expr
        body = body.replace(from_expr, to_expr)
    (root / (name + "-helper.nl")).write_text(declaration + functions + body)


contrast("product", """struct Reading { value: u8, untouched: u8 }
""", """
fn observe(input: ref<read,Reading>) -> u8 { read(input@value) }
fn revise(output: ref<write,Reading>, value: u8) -> u8 { replace(output@value, value) }
""", """
fn main() -> unit {
    let reading = Reading { value: u8(23), untouched: u8(71) };
    let seen = loan_read(reading) { |r| read(r@value) };
    let old = loan_write(reading) { |w| replace(w@value, u8(41)) };
    let current = loan_read(reading) { |r| read(r@value) };
    assert(seen == u8(23));
    assert(old == u8(23));
    assert(current == u8(41));
    assert(reading@untouched == u8(71));
    unit
}
""", (("read(r@value)", "observe(r)"), ("replace(w@value, u8(41))", "revise(w, u8(41))")))

for family, name, first, next_, ready, idle in (
    ("sum", "Signal", "Signal::Reading(u8(23))", "Signal::Idle", "Reading", "Idle"),
    ("option", "Option<u8>", "Option<u8>::Some(u8(23))", "Option<u8>::None", "Some", "None"),
):
    declaration = "sum Signal { Idle, Reading(u8) }\n" if family == "sum" else ""
    declaration += f"""
fn sample(value: {name}) -> u8 {{
    match value {{
        {ready}(payload) => {{ payload }},
        {idle} => {{ u8(47) }},
    }}
}}
"""
    contrast(family, declaration, f"""
fn observe(input: ref<read,{name}>) -> {name} {{ read(input) }}
fn revise(output: ref<write,{name}>, value: {name}) -> {name} {{ replace(output, value) }}
""", f"""
fn main() -> unit {{
    let input = {first};
    let independent = {first};
    let seen = loan_read(input) {{ |r| read(r) }};
    let old = loan_write(input) {{ |w| replace(w, {next_}) }};
    let current = loan_read(input) {{ |r| read(r) }};
    let seen_value = sample(seen);
    let old_value = sample(old);
    let current_value = sample(current);
    let independent_value = sample(independent);
    assert(seen_value == u8(23));
    assert(old_value == u8(23));
    assert(current_value == u8(47));
    assert(independent_value == u8(23));
    unit
}}
""", (("read(r)", "observe(r)"), (f"replace(w, {next_})", f"revise(w, {next_})")))

contrast("array", "", """fn observe(input: ref<read,Array<u8,3>>, index: usize) -> u8 {
    read(element(array_span(input), index))
}
fn revise(output: ref<write,Array<u8,3>>, value: u8) -> u8 {
    replace(element(array_span(output), usize(1)), value)
}
""".replace(", index: usize", "").replace(", index)", ", usize(1))"), """
fn main() -> unit {
    let input = Array<u8,3>{u8(71), u8(23), u8(83)};
    let seen = loan_read(input) { |r| read(element(array_span(r), usize(1))) };
    let old = loan_write(input) { |w| replace(element(array_span(w), usize(1)), u8(41)) };
    let current = loan_read(input) { |r| read(element(array_span(r), usize(1))) };
    let left = loan_read(input) { |r| read(element(array_span(r), usize(0))) };
    let right = loan_read(input) { |r| read(element(array_span(r), usize(2))) };
    assert(seen == u8(23));
    assert(old == u8(23));
    assert(current == u8(41));
    assert(left == u8(71));
    assert(right == u8(83));
    unit
}
""", (("read(element(array_span(r), usize(1)))", "observe(r)"),
      ("replace(element(array_span(w), usize(1)), u8(41))", "revise(w, u8(41))")))

source = (root / "sum-helper.nl").read_text()
negatives = {
    "read-mode": source.replace("loan_write(input) { |w| revise", "loan_read(input) { |w| revise"),
    "wrong-referent": source.replace("let input = Signal::Reading(u8(23));", "let input = Option<u8>::Some(u8(23));"),
    "closed-scope": source.replace("loan_read(input) { |r| observe(r) }", "observe(loan_read(input) { |r| r })", 1),
    "ineligible": "fn ignore(input: ref<read,LifetimeDomain>) -> unit { unit }\nfn main() -> unit { unit }\n",
    "array-bounds": (root / "array-helper.nl").read_text().replace("replace(element(array_span(output), usize(1))", "replace(element(array_span(output), usize(3))"),
}
for name, program in negatives.items():
    (root / (name + ".nl")).write_text(program)
