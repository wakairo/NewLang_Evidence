from itertools import product
import collections, json, pathlib, re, subprocess, sys

home = pathlib.Path(__file__).resolve().parent
driver = sys.argv[1]
source_dir = home / "explore"
source_dir.mkdir(exist_ok=True)
log_dir = home / "raw" / "explore"
log_dir.mkdir(exist_ok=True)
template = """fn change(input: Array<u8,3>, index: usize, length: usize, write: bool, incoming: u8) -> Array<u8,3> {
    let copied = input;
    BEFORE
    loan_write(copied) { |root|
        let whole = array_span(root);
        let view = VIEW;
        let end = len(view);
        SETUP
        STMT
        unit
    };
    copied
}
fn main() -> unit {
    let original = Array<u8,3>{u8(29), u8(57), u8(83)};
    let written = change(original, usize(INDEX), usize(LENGTH), u8(0) == u8(0), u8(71));
    let untouched = change(written, usize(SKIP), usize(SKIP_LENGTH), u8(0) == u8(1), u8(103));
    untouched;
    unit
}
"""
seq = 0
counts = collections.Counter()
caught = []
print_details = (sys.argv[2] != "quiet") if len(sys.argv) > 2 else False

def try_(name, *, body=None, cond="index < end", where="element(view, index)",
         view="whole", setup="", before="", written=0, skipped=2, length=2, skip_len=0):
    global seq
    seq += 1
    stmt = body or "if (COND) { WRITE; unit } else { unit };"
    stmt = stmt.replace("WRITE", f"replace({where}, incoming)").replace("COND", cond)
    data = template
    for token, value in [("BEFORE", before), ("VIEW", view), ("SETUP", setup), ("STMT", stmt),
                         ("SKIP_LENGTH", skip_len), ("LENGTH", length),
                         ("INDEX", written), ("SKIP", skipped)]:
        data = data.replace(token, str(value))
    path = source_dir / f"{seq:03}-{name}.nl"
    path.write_text(data)
    r = subprocess.run([driver, "--check", str(path)], capture_output=True, timeout=60)
    text = r.stderr.decode()
    first = text.splitlines()[0] if text else ""
    key = re.search(r':(\d+):(\d+):.*?\[([^\]]+)', first)
    status = key[3] if key else "-"
    row = dict(file=path.name, rc=r.returncode, message=first, code=status)
    print(json.dumps(row))
    counts[status] += 1
    if r.returncode and ("let written" in text or "let untouched" in text or not key):
        caught.append(path.name)
        (log_dir / (path.stem + ".err")).write_bytes(r.stderr)
        if print_details:
            print(path.name, first, file=sys.stderr)

one = "subspan(whole, usize(1), usize(1))"
two = "subspan(whole, usize(1), usize(2))"
for view, cond, skip in product(
    [one, two, "whole"],
    ["index < end", "index == usize(0)", "index <= usize(0)", "index > usize(0) && index < usize(2)",
     "index == usize(0) && index < length", "index < length && index == usize(0)",
     "index < end && write == (u8(0) == u8(0))", "write == (u8(0) == u8(0)) && index < end",
     "index < end || index == usize(0)", "index == usize(0) || index < end",
     "index <= usize(0) && index < end", "index < end && index <= usize(0)",
     "index < length && index < end", "index < end && index < length",
     "index == length && index < end", "index < end && index == length",
     "index < end && index != usize(0)", "index != usize(0) && index < end",
     "index >= usize(1) && index < end", "index < end && index >= usize(1)"],
    [0, 3],
):
    try_("guarded", cond=cond, view=view, written=int(" > " in cond or ">= " in cond), skipped=skip)
for cond, transform, skip in product(
    ["index == usize(0)", "index < usize(1)", "index > usize(0) && index < usize(2)",
     "index < end && index > usize(0)", "index < length && index == usize(0)",
     "index == usize(0) && index < length"],
    ["index", "index + usize(0)", "index * usize(2)", "index - usize(1)",
     "usize(u8(index))", "{ let alias = index; alias }"],
    [0, 3],
):
    try_("computed", cond=cond, where=f"element(view, {transform})", view=two,
         written=int(" > " in cond), skipped=skip)
for stmt, cond in product([
    "let target = if (COND) { element(view, index) } else { element(view, usize(0)) }; replace(target, incoming);",
    "if (COND) { let selected = index; replace(element(view, selected), incoming); unit } else { unit };",
    "if (COND) { assert(index == usize(1)); WRITE; unit } else { unit };",
    "if (COND) { WRITE; unit } else { replace(element(view, usize(0)), incoming); unit };",
    "if (COND) { unit } else { WRITE; unit };",
    "if (write) { if (COND) { WRITE; unit } else { unit }; unit } else { unit };",
    "if (COND) { if (write) { WRITE; unit } else { unit }; unit } else { unit };"
], ["index < end", "index == usize(0)", "index >= end", "index != usize(0)"]):
    try_("structure", body=stmt, cond=cond, view=one)
for cond in ["index >= end", "index != usize(0)", "end <= index"]:
    try_("early", before=f"let end = loan_read(input) {{ |r| len({one.replace('whole', 'array_span(r)')}) }}; if ({cond}) {{ return copied; }} else {{ unit }};",
         view=one, body="WRITE;")
print(counts, *caught, sep="\n", file=sys.stderr)
