from pathlib import Path

root = Path(__file__).resolve().parent
cases = root / "cases"
rows = []

def emit(name, loop, expected, *, args="", actual="", mode="cli"):
    if mode == "fragment":
        text = loop + "\n"
    else:
        text = (f"fn calculate({args}) -> usize {{\n    {loop}\n}}\n"
                f"fn main() -> unit {{\n    let observed = calculate({actual});\n"
                "    observed;\n    unit\n}\n")
    (cases / (name + ".pank")).write_text(text)
    rows.append((name, mode, str(expected)))

regular = """loop (cursor = usize(1)) {
        let difference = cursor - usize(1);
        if (cursor < usize(3)) { continue(cursor + usize(1)); }
        else { break difference; }
    }"""
alias = regular.replace("let difference = cursor", "let saved = cursor;\n        let difference = saved")
emit("entry-one", regular, "native 2")
emit("alias-one", alias, "native 2")
emit("other-lower", alias.replace("cursor = usize(1)", "cursor = usize(4)")
     .replace("saved - usize(1)", "saved - usize(4)")
     .replace("cursor < usize(3)", "cursor < usize(7)"), "native 3")
two = alias.replace("if (cursor < usize(3)) { continue(cursor + usize(1)); }\n        else { break difference; }",
    """if (cursor < usize(2)) { continue(cursor + usize(1)); }
        else { if (cursor < usize(4)) { continue(cursor + usize(1)); }
               else { break difference; } }""")
emit("two-continues", two, "native 3")
emit("zero-entry", alias.replace("cursor = usize(1)", "cursor = usize(0)"), "reject before emission")
emit("one-bad-continue", two.replace("cursor < usize(4)) { continue(cursor + usize(1));",
                                     "cursor < usize(4)) { continue(usize(0));"), "reject before emission")
emit("other-value", alias.replace("let saved = cursor", "let saved = other"), "reject before emission",
     args="other: usize", actual="usize(0)")
emit("shadow-zero", alias.replace("let saved = cursor", "let saved = { let cursor = usize(0); cursor }"),
     "reject before emission")
unreachable = regular.replace("if (cursor < usize(3)) { continue(cursor + usize(1)); }\n        else { break difference; }",
    """if (cursor < usize(1)) { continue(usize(0)); }
        else { if (cursor < usize(3)) { continue(cursor + usize(1)); }
               else { break difference; } }""")
emit("unreachable-continue", unreachable, "native 2")
early = regular.replace("let difference = cursor",
    """if (stop) { return usize(9); } else { unit };
        let difference = cursor""")
emit("return-fast", early, "native 9", args="stop: bool", actual="usize(0)==usize(0)")
emit("return-normal", early, "native 2", args="stop: bool", actual="usize(0)==usize(1)")
emit("fragment-one", regular, "CHECK success", mode="fragment")
emit("fragment-zero", regular.replace("cursor = usize(1)", "cursor = usize(0)"), "reject CHECK", mode="fragment")
root.joinpath("matrix.tsv").write_text("".join("\t".join(row)+"\n" for row in rows))
