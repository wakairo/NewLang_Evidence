from pathlib import Path

root = Path(__file__).resolve().parent / "cases"
fixed = (root / "fixed-field-f.pank").read_text()
start = "    assert(amount <= usize(255));\n"
loan = "loan_write(bins@octet)"
body = """        let narrowed = u8(amount);
        replace(target, narrowed);"""
dest = """        let narrowed = u8(amount);
        replace(target, narrowed);"""
writer = """    loan_write(bins@octet) { |target|
        let narrowed = u8(amount);
        replace(target, narrowed);
        unit
    };"""
sibling_stmt = "    let observed = bins@octet;\n"
cases = {
    "fixed-copy": fixed.replace(start, start + "    let alias = amount;\n")
                        .replace("u8(amount)", "u8(alias)"),
    "fixed-copy-inside": fixed.replace(body, "        let alias = amount;\n" + dest.replace("u8(amount)", "u8(alias)")),
    "fixed-inline-actual": fixed.replace(body, "        replace(target, u8(amount));"),
    "fixed-assert-inside": fixed.replace(start, "").replace(body, "        " + start.strip() + "\n" + body),
    "fixed-assert-block": fixed.replace(start, "    { assert(amount <= usize(255)); unit };\n"),
    "fixed-no-assert": fixed.replace(start, ""),
    "fixed-loose": fixed.replace("usize(42)", "usize(256)").replace("usize(255)", "usize(256)"),
    "fixed-other": fixed.replace(start, start + "    let other = usize(42);\n").replace("u8(amount)", "u8(other)"),
    "fixed-shadow": fixed.replace(body, "        let u8 = usize(43);\n" + body),
    "fixed-read-capability": fixed.replace(loan, "loan_read(bins@octet)"),
    "fixed-conflicting-loan": fixed.replace("        replace(target, narrowed);",
        "        loan_write(bins@octet) { |other| replace(other, narrowed); unit };"),
    "fixed-ref-operand": fixed.replace("u8(amount)", "u8(target)"),
    "fixed-u16": fixed.replace("let amount = usize(42);", "let amount = u16(42);")
                      .replace("amount <= usize(255)", "amount <= u16(255)"),
    "fixed-u8-widen": fixed.replace("let amount = usize(42);", "let amount = u8(42);")
                          .replace(start, "").replace("u8(amount)", "usize(amount)")
                          .replace("replace(target, narrowed);", "narrowed;"),
    "fixed-proven-block": fixed.replace("u8(amount)", "u8({ amount })"),
    "scalar-write": fixed.replace("struct Bins { count: usize, octet: u8 }\n", "")
                         .replace("let bins = Bins { count: usize(0), octet: u8(1) };", "let target_value = u8(1);")
                         .replace("bins@octet", "target_value"),
    "scalar-read-tail": fixed.replace("struct Bins { count: usize, octet: u8 }\n", "")
                             .replace("let bins = Bins { count: usize(0), octet: u8(1) };", "let target_value = u8(1);")
                             .replace(writer, "    let observed = loan_read(target_value) { |scope|\n        u8(amount)\n    };")
                             .replace(sibling_stmt, ""),
}
short = fixed.replace(start, "").replace("let narrowed = u8(amount);",
    "let narrowed = if (amount <= usize(255) && u8(amount) == u8(42)) { u8(42) } else { u8(3) };")
cases["fixed-short-and"] = short
cases["fixed-short-skips"] = short.replace("amount = usize(42)", "amount = usize(256)")
cases["fixed-short-wrong-edge"] = short.replace("&&", "||").replace("amount = usize(42)", "amount = usize(256)")
cases["fixed-short-block"] = short.replace("u8(amount) ==", "u8({ amount }) ==")
cases["fixed-helper-unknown"] = (fixed.replace("fn main() -> unit {", "fn install(amount: usize) -> u8 {")
    .replace("    let amount = usize(42);\n", "").replace("    observed;\n    unit", "    observed") + """fn main() -> unit {
    let observed = install(usize(255));
    observed;
    unit
}
""")
old_width = fixed.replace("count: usize(0)", "count: usize(42)").replace(
    "    let amount = usize(42);\n" + start,
    "    let saved = bins@count;\n    assert(saved <= usize(255));\n"
    "    loan_write(bins@count) { |writer| replace(writer, usize(256)); unit };\n",
)
cases["fixed-saved"] = old_width.replace("u8(amount)", "u8(saved)")
cases["fixed-stale"] = old_width.replace(body, "        let current = bins@count;\n" + body.replace("u8(amount)", "u8(current)"))
cases["fixed-fresh"] = cases["fixed-stale"].replace("        let narrowed", "        assert(current <= usize(255));\n        let narrowed").replace("usize(256)", "usize(197)")
cases["scalar-read-writing"] = cases["scalar-write"].replace(
    "loan_write(target_value)", "loan_read(target_value)")
cases["scalar-pointer-read-tail"] = cases["scalar-read-tail"].replace(
    "    let observed = loan_read(target_value)",
    "    let pointer = loan_read(target_value) { |r| ptr_from_ref(r) };\n"
    "    let observed = loan_read_ptr(pointer)")
cases["scalar-byte-to-u8"] = cases["scalar-write"].replace(
    "let amount = usize(42);", "let source = u8(42);\n    let amount = byte(source);"
).replace(start, "")
cases["scalar-uintptr-to-u8"] = cases["scalar-write"].replace(
    "let amount = usize(42);", "let source = usize(42);\n    let amount = uintptr(source);"
).replace(start, "")
cases["fixed-escape"] = fixed.replace(writer, writer.replace(
    "    loan_write", "    let escaped = loan_write").replace("        unit\n", "        target\n"))
for name, text in cases.items():
    (root / f"{name}.pank").write_text(text)
