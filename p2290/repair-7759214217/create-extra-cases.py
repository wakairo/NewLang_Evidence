from pathlib import Path

root = Path(__file__).resolve().parent
sources = root / "cases"
extra = root / "extra-cases"
extra.mkdir()
fixed = (sources / "fixed-field-f.pank").read_text()
short_and = (sources / "fixed-short-and.pank").read_text()
short_or = short_and.replace("amount <= usize(255) &&", "amount > usize(255) ||")
examples = {
    "inside-short-or-entered": short_or,
    "inside-short-or-skipped": short_or.replace("amount = usize(42)", "amount = usize(256)"),
    "inside-short-or-wrong-edge": short_and.replace("amount <= usize(255) &&", "amount >= usize(255) ||"),
    "inside-short-or-sibling-proof": short_or.replace(
        "let narrowed", "let other = usize(42);\n        let narrowed",
    ).replace("amount > usize(255)", "other > usize(255)"),
    "inside-guard-flipped": fixed.replace("amount <= usize(255)", "usize(255) >= amount"),
    "inside-one-block": fixed.replace("let narrowed = u8(amount);", "let narrowed = { u8(amount) };"),
    "field-read-tail": fixed.replace(
        "    loan_write(bins@octet) { |target|\n        let narrowed = u8(amount);\n        replace(target, narrowed);\n        unit\n    };\n    let observed = bins@octet;",
        "    let observed = loan_read(bins@octet) { |field| u8(amount) };",
    ),
}
for name, text in examples.items():
    assert text != fixed and text != short_and
    (extra / (name + ".pank")).write_text(text)
