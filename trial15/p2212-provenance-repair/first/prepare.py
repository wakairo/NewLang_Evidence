from pathlib import Path

root = Path(__file__).resolve().parent
target = root / "public-inputs"
fixtures = Path("/workspace/scratch/p2212-trial15/source/tests/p2212")
bound = (fixtures / "helper-discard-0.nl").read_text()
bound_writer = "        let previous = change_mode(cell, u8(149));\n        previous\n"
direct = bound.replace(bound_writer, "        change_mode(cell, u8(149))\n")
unrelated = "    let substitute = u8(37);\n    substitute\n"
writer_other = "    let displaced = replace(cell, incoming);\n    u8(37)\n"
no_statements = lambda s: s.replace("    latch@mode;\n    latch@mask;\n", "")
index1 = (fixtures / "helper-discard-copy-1.nl").read_text()
index1_direct = index1.replace(
    "        let displaced = update_slot(permit, desired);\n        displaced\n",
    "        update_slot(permit, desired)\n"
)
cases = {
    "bound-old-0": bound,
    "direct-old-0": direct,
    "bound-old-1": index1,
    "direct-old-1": index1_direct,
    "direct-with-scalar-prefix": direct.replace("        change_mode(cell, u8(149))\n",
        "        let desired = u8(149);\n        change_mode(cell, desired)\n"),
    "direct-with-ref-copy": direct.replace("        change_mode(cell, u8(149))\n",
        "        let alias = cell;\n        change_mode(alias, u8(149))\n"),
    "direct-unrelated-helper": direct.replace("    displaced\n", unrelated),
    "bound-unrelated-helper": bound.replace("    displaced\n", unrelated),
    "direct-unrelated-writer": direct.replace("    replace(cell, incoming)\n", writer_other),
    "bound-unrelated-writer": bound.replace("    replace(cell, incoming)\n", writer_other),
    "direct-extra-change": direct.replace("        change_mode(cell, u8(149))\n",
        "        replace(cell, u8(37));\n        change_mode(cell, u8(149))\n"),
    "legacy-unrelated-helper": no_statements(direct.replace("    displaced\n", unrelated)),
    "legacy-unrelated-writer": no_statements(direct.replace("    replace(cell, incoming)\n", writer_other)),
}
assert direct != bound and index1_direct != index1
assert len(set(cases.values())) == len(cases)
for name, source in cases.items():
    (target / f"{name}.nl").write_text(source)
