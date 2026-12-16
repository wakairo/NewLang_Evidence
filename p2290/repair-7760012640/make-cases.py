from pathlib import Path

root = Path(__file__).resolve().parent
cases = root / "cases"
fixed = (cases / "fixed-source-fragment.pank").read_text()
rows = [("fixed-source-fragment", "source", "source", False)]

def add(name, source, parse="source", check=None, seed=False):
    if not source.endswith("\n"):
        source += "\n"
    (cases / (name + ".pank")).write_text(source)
    rows.append((name, parse, check or parse, seed))

add("zero", fixed.replace("usize(42)", "usize(0)"))
add("upper-bound", fixed.replace("usize(42)", "usize(255)"))
add("copy-before", fixed.replace("    assert", "    let alias = amount;\n    assert").replace("u8(amount)", "u8(alias)"))
add("copy-after", fixed.replace("    u8(amount)", "    let alias = amount;\n    u8(alias)"))
add("comparison-copy", fixed.replace(
    "assert(amount <= usize(255));", "let in_range = amount <= usize(255); let saved = in_range; assert(saved);",
))
add("transposed-comparison", fixed.replace("amount <= usize(255)", "usize(255) >= amount"))
add("nested-use", fixed.replace("u8(amount)", "{ let saved = amount; u8(saved) }"))
add("prior-block-assertion", fixed.replace("assert(amount <= usize(255));", "{assert(amount <= usize(255)); unit};"))
add("block-operand-unselected", fixed.replace("u8(amount)", "u8({ amount })"))
add("independent-known-equal", fixed.replace("u8(amount)", "let other = usize(42); u8(other)"))
add("shadowed-copy", fixed.replace("u8(amount)", "{ let amount = usize(42); u8(amount) }"))
add("shadowed-callee", fixed.replace("u8(amount)", "let u8 = usize(42); u8(amount)"))
add("no-guard", fixed.replace("    assert(amount <= usize(255));\n", ""))
add("weak-guard", fixed.replace("usize(42)", "usize(256)").replace("<= usize(255)", "<= usize(256)"))
add("assert-fails", fixed.replace("usize(42)", "usize(256)"))
add("source-binding", "let octet = " + fixed.rstrip() + ";")
add("source-discard", fixed.rstrip() + ";")
add("source-logical-and", "{let n=usize(42); if (n <= usize(255) && u8(n)==u8(42)) {u8(1)} else {u8(0)}}")
add("source-logical-and-skips", "{let n=usize(256); if (n <= usize(255) && u8(n)==u8(42)) {u8(1)} else {u8(0)}}")
add("source-logical-or", "{let n=usize(42); if (n > usize(255) || u8(n)==u8(42)) {u8(1)} else {u8(0)}}")
add("source-logical-wrong-edge", "{let n=usize(256); if (n <= usize(255) || u8(n)==u8(42)) {u8(1)} else {u8(0)}}")
add("unknown-guarded", "{assert(input <= usize(255)); let saved=input; u8(saved)}", seed=True)
add("unknown-other-guard", "{assert(stored <= usize(255)); let saved=input; u8(saved)}", seed=True)
add("unknown-weak", "{assert(input <= usize(256)); u8(input)}", seed=True)
add("unknown-signed-guard", "{let v=i16(42); assert(i16(0)<=v && v<=i16(255)); u8(v)}")
add("other-width-u16", fixed.replace("usize(", "u16("))
add("other-width-to-u16", fixed.replace("u8(amount)", "u16(amount)"))
add("no-widen-special", "{let value=u8(42); usize(value)}")
add("byte-into-integer", "{let value=u8(42); let raw=byte(value); u8(raw)}")
add("usize-to-uintptr", "{let amount=usize(42); uintptr(amount)}")
add("loan-scalar-root", """{
    let amount=usize(42); assert(amount<=usize(255));
    let octet=u8(1);
    loan_write(octet) { |target| replace(target,u8(amount)); unit };
    octet
}""")
add("loan-scalar-read-root", """{
    let amount=usize(42); assert(amount<=usize(255));
    let octet=u8(1); loan_read(octet) { |reader| u8(amount) }
}""")
add("type-core", "usize", "type")
add("type-source-block-mismatch", fixed, "source", "type")
add("expression-u8-stored-unproved", "u8(stored)", "expression", seed=True)
add("expression-user-binding", "stored", "expression", seed=True)
add("expression-source-block-mismatch", fixed, "source", "expression")
add("binding-supported", "let alias=stored", "binding", seed=True)
add("binding-u8-unproved", "let alias=u8(stored)", "binding", seed=True)
add("binding-source-initializer", "let alias=" + fixed.rstrip(), "source", "binding")
add("loan-header", "loan read stored as r {}", "loan", seed=True)
add("loan-source-block-mismatch", fixed, "source", "loan")
(root / "matrix.tsv").write_text("".join(
    "\t".join((name, parse, check, "seed" if seed else "-")) + "\n"
    for name, parse, check, seed in rows
))
