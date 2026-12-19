from hashlib import sha256
import json
from pathlib import Path


root = Path(__file__).resolve().parent / "first"
source = (root / "array-call-lexical.nl").read_text()
names = {
    "array-call-lexical": (source, 0, None),
    "array-call-renamed": (source.replace("array_element", "pick_value"), 0, None),
    "array-call-shadow": (source.replace(
        "    let called =",
        "    let array_element = u8(55);\n    let called =",
    ), 3, "P3-NOT-CALLABLE"),
    "array-call-arity": (source.replace(
        "fn array_element(first: u8, effect: u8) -> u8 {\n    effect;",
        "fn array_element(first: u8) -> u8 {",
    ), 3, "P3-ARITY"),
    "array-call-bounds": (source.replace(
        "replace(element(slot, usize(0))", "replace(element(slot, usize(1))",
    ), 3, "SPAN-ELEMENT-BOUNDS"),
}


manifest = {}
for name, (contents, status, reason) in names.items():
    path = root / f"{name}.nl"
    if name != "array-call-lexical":
        assert source != contents
        path.write_text(contents)
    manifest[path.name] = {
        "bytes": len(path.read_bytes()),
        "sha256": sha256(path.read_bytes()).hexdigest(),
        "status": status,
        "reason": reason,
    }
manifest["array-call-lexical.nl"]["native"] = [
    "returned 91", "argument now 7", "old 39", "current 73",
    "None sibling marker 12", "unchanged original 39",
]
manifest["array-call-renamed.nl"]["native"] = manifest["array-call-lexical.nl"]["native"]
(root / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
appended = {}
joined = (root / "array-write-join.nl").read_text().replace(
    "update(original, true)", "update(original, u8(1) == u8(1))",
).replace("update(original, false)", "update(original, u8(0) == u8(1))")
(root / "array-write-join-checked.nl").write_text(joined)
selected = """    let incoming = if (chosen) { u8(72) } else { u8(79) };
    loan_write(copy) { |root|
        replace(element(array_span(root), usize(1)), incoming);
        unit
    };
"""
start = joined.index("    if (chosen)")
end = joined.index("    copy\n", start)
(root / "array-write-selected.nl").write_text(joined[:start] + selected + joined[end:])
match = (root / "array-match-in-loan.nl").read_text()
(root / "array-match-bounds.nl").write_text(match.replace("index < len", "index <= len"))
(root / "array-match-arm-write.nl").write_text(match.replace(
    "    loan_read(input)", "    let status = u8(0);\n    loan_read(input)",
).replace("Some(value) => { value }", """Some(value) => {
                loan_write(status) { |target| store(target, u8(1)) };
                value
            }"""))
for name, values, reason in (
    ("array-match-in-loan.nl", [39, 19, 0], None),
    ("array-match-bounds.nl", [], "SPAN-ELEMENT-BOUNDS"),
    ("array-match-arm-write.nl", [], "RESULT-MATCH-CONTINUATION"),
    ("array-write-carry.nl", [72, 79, 31, 54], None),
    ("array-write-join-checked.nl", [], "P6-JOIN-PRECISION"),
    ("array-write-selected.nl", [72, 79, 31, 54], None),
):
    content = (root / name).read_bytes()
    appended[name] = {"bytes": len(content), "sha256": sha256(content).hexdigest(),
                      "status": 3 if reason else 0, "reason": reason, "native": values}
(root / "append-manifest.json").write_text(json.dumps(appended, indent=2) + "\n")
