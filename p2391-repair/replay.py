from hashlib import sha256
from pathlib import Path
import json
import re
import resource
import subprocess
import sys

repo = Path("/workspace/scratch/p2383/source")
root = Path(__file__).parent
resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
inputs = root / "inputs"

def replace_one(s, before, after):
    assert s.count(before) == 1, before
    return s.replace(before, after)

if not inputs.exists():
    inputs.mkdir()
    scalar = (repo / "tests/p2383/one_scalar.nl").read_text()
    original_read = "read(current)"
    call = "stage_contrast();"
    refs = {
        "reference-identifier-block": "read({ current })",
        "reference-produced-block": "read({ ref_from_ptr(read, p, stable) })",
        "reference-bound-block": "let selected = { current };\n                read(selected)",
        "reference-bound-inner": (
            "let selected = {\n"
            "                    let inner = ref_from_ptr(read, p, stable);\n"
            "                    { inner }\n"
            "                };\n                read(selected)"
        ),
        "reference-shadow-block": (
            "read({ let current = ref_from_ptr(read, p, stable); current })"
        ),
        "reference-wrong-domain": (
            "read({ let wrong = lifetime_domain();\n"
            "                    loan_read(wrong) { |stable| ref_from_ptr(read, p, stable) } })"
        ),
        "reference-scope-escape": "{ current }",
    }
    examples = {"one-scalar": scalar}
    for name, expression in refs.items():
        examples[name] = replace_one(scalar, original_read, expression)
    examples["if-call-true"] = replace_one(
        scalar, call, "if (true) { stage_contrast() } else { u8(0) };")
    examples["if-call-false"] = replace_one(
        scalar, call, "if (false) { u8(0) } else { stage_contrast() };")
    allocation = scalar[scalar.index("    match try_allocate_one"):scalar.index("\n}\n\nfn main")]
    nested = "\n".join("    " + line for line in allocation.splitlines())
    examples["if-trial-true"] = replace_one(
        scalar, allocation, "    if (true) {\n" + nested + "\n    } else { u8(0) }")
    examples["if-trial-false"] = replace_one(
        scalar, allocation, "    if (false) { u8(0) } else {\n" + nested + "\n    }")
    before = (repo / "tests/p2391/before.nl").read_text()
    after = (repo / "tests/p2391/after.nl").read_text()
    examples["v-before"] = before
    examples["v-after"] = after
    close = before[before.index("            let first_empty"):before.index("            outcome\n")]
    examples["close-first-in-both-arms"] = replace_one(
        replace_one(replace_one(before, close, ""), "None => { StageOutcome::NoRoute },",
                    "None => {\n" + "".join("        " + line for line in close.splitlines(True)) +
                    "                    StageOutcome::NoRoute\n                },"),
        "                    prepared\n",
        "".join("        " + line for line in close.splitlines(True)) +
        "                    prepared\n")
    for name, program in examples.items():
        (inputs / f"{name}.nl").write_text(program)

compiler = Path(sys.argv[1])
run = root / sys.argv[2]
run.mkdir()
rows = {}

for src in sorted(inputs.glob("*.nl")):
    case = run / src.stem
    case.mkdir()
    row = {"sha256": sha256(src.read_bytes()).hexdigest()}
    def measure(name, argv):
        result = subprocess.run([str(s) for s in argv], capture_output=True, timeout=90)
        info = {"rc": result.returncode, "stdout": len(result.stdout)}
        if result.stderr:
            (case / (name + ".stderr")).write_bytes(result.stderr)
            info["first"] = result.stderr.decode(errors="replace").splitlines()[0]
        if result.stdout:
            (case / (name + (".c" if name == "emit" else ".stdout"))).write_bytes(result.stdout)
        row[name] = info
        return result

    check = measure("check", (compiler, "--check", src))
    emit = measure("emit", (compiler, src))
    old = case / "old.c"
    marker = b"/* old evidence */\n"
    old.write_bytes(marker)
    stat = old.stat()
    named = measure("named", (compiler, "--emit-c17-to", old, src))
    if named.returncode:
        after = old.stat()
        assert old.read_bytes() == marker and (stat.st_ino, stat.st_mtime_ns) == (after.st_ino, after.st_mtime_ns)
        assert not named.stdout and not emit.stdout
        row["preserved"] = True
    else:
        assert old.read_bytes() == emit.stdout
    if emit.returncode == 0 and emit.stdout and not src.stem.startswith("v-"):
        for optimization in ("O0", "O2"):
            exe = case / "exe"
            build = measure(optimization, ("gcc", "-std=c17", "-pedantic-errors", "-Wall",
                                          "-Wextra", "-Werror", "-" + optimization,
                                          case / "emit.c", "-o", exe))
            if not build.returncode and src.stem != "close-first-in-both-arms":
                measure("native-" + optimization, (exe,))
            if exe.exists():
                exe.unlink()
    rows[src.stem] = row

(run / "results.json").write_text(json.dumps(rows, indent=2) + "\n")
for name, row in rows.items():
    diag = re.search(r"\[([A-Z0-9-]+)\]", row["check"].get("first", "") + " " + row["emit"].get("first", ""))
    print(name, "CHECK", row["check"]["rc"], "C17", row["emit"]["rc"],
          "strict", tuple(row.get(o, {}).get("rc") for o in ("O0", "O2")),
          "native", tuple(row.get("native-" + o, {}).get("rc") for o in ("O0", "O2")),
          diag.group(1) if diag else "", flush=True)
