"""Freeze P's independently constructed Array call controls and oracles."""

import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
FIRST = HERE / "first"
HELPER = """fn update(input: Array<u8,3>, index: usize, incoming: u8) -> Array<u8,3> {
    let copy = input;
    loan_write(copy) { |root|
        let window = subspan(array_span(root), usize(1), usize(2));
        if (index < len(window)) {
            replace(element(window, index), incoming);
            unit
        } else { unit };
        unit
    };
    copy
}

fn at(input: Array<u8,3>, index: usize) -> u8 {
    loan_read(input) { |root|
        let window = array_span(root);
        if (index < len(window)) { read(element(window, index)) } else { u8(0) }
    }
}

fn main() -> unit {
    let original = Array<u8,3>{u8(31), u8(54), u8(89)};
"""
END = "    unit\n}\n"
WRITE = "    let written = update(original, usize(0), u8(72));\n"
SKIP = "    let skipped = update(original, usize(2), u8(199));\n"
STREAM = (
    WRITE
    + "    let skipped = update(written, usize(2), u8(199));\n"
    + "    let later = update(skipped, usize(1), u8(97));\n"
)


def observe(name, values):
    return "".join(
        f"    let {name}_{i} = at({name}, usize({i}));\n"
        f"    assert({name}_{i} == u8({value}));\n"
        for i, value in enumerate(values)
    )


ORIGINAL = observe("original", (31, 54, 89))
WRITE_VALUES = observe("written", (31, 72, 89))
SKIP_VALUES = observe("skipped", (31, 54, 89))
STREAM_VALUES = (
    WRITE_VALUES + observe("skipped", (31, 72, 89)) +
    observe("later", (31, 72, 97)) + ORIGINAL
)
CASES = {
    "01_same_span_write.nl": (HELPER + WRITE + WRITE_VALUES + ORIGINAL + END,
                              "31,72,89; original 31,54,89"),
    "02_same_span_skip.nl": (HELPER + SKIP + SKIP_VALUES + ORIGINAL + END,
                             "unchanged 31,54,89; original 31,54,89"),
    "03_same_span_stream.nl": (HELPER + STREAM + STREAM_VALUES + END,
                               "write 31,72,89; skip 31,72,89; write 31,72,97; original 31,54,89"),
    "04_same_span_copy.nl": (
        HELPER.replace("if (index < len(window)) {\n            replace(element(window, index), incoming);",
                       "let held = index;\n        if (held < len(window)) {\n            replace(element(window, held), incoming);",
                       1) + STREAM + STREAM_VALUES + END,
        "same stream with an immutable Copy of the actual index",
    ),
    "05_inclusive_oob.nl": (
        HELPER.replace("if (index < len(window))", "if (index <= len(window))", 1)
        + SKIP + SKIP_VALUES + END,
        "reject index == len(window) on a reached write edge",
    ),
    "06_other_index_oob.nl": (
        HELPER.replace("element(window, index), incoming",
                       "element(window, usize(2)), incoming", 1)
        + WRITE + WRITE_VALUES + END,
        "reject a different out-of-bounds index",
    ),
    "07_skip_then_write.nl": (
        HELPER + SKIP + "    let written = update(skipped, usize(0), u8(72));\n"
        + SKIP_VALUES + WRITE_VALUES + ORIGINAL + END,
        "skip 31,54,89 then write 31,72,89",
    ),
}
short = (HERE / "source/tests/p2338/array-other-length-fault.nl").read_text()
assert short.count("let other = subspan(view, usize(0), usize(1));") == 1
CASES["08_copied_extent_fault.nl"] = (
    short.replace("let other = subspan(view, usize(0), usize(1));",
                  "let width = usize(1);\n        let extent = width;\n"
                  "        let other = subspan(view, usize(0), extent);"),
    "ordinary CHECK/C17 pass; every wrapped allocation failure is a resource failure",
)

rows = {}
for name, (source, oracle) in CASES.items():
    data = source.encode()
    with (FIRST / name).open("xb") as f:
        f.write(data)
    rows[name] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
                  "oracle": oracle}
(FIRST / "oracles.json").write_text(json.dumps(rows, indent=2) + "\n")
