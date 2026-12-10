import hashlib
import itertools
import json
import pathlib
import subprocess
import tempfile

source = pathlib.Path("/workspace/p1544-6afecbd5/p2175-ordinary-if-edges/two-normal-scalar-repair/source")
evidence = pathlib.Path("/workspace/p1544-6afecbd5/p2177-phase1")
pin = "cdb458e70a6ceb41c99a9aa06520246df4a3fca5"
cmake = "/workspace/newlang-tools/bin/cmake"

def run(*args):
    return subprocess.run(args, cwd=source, capture_output=True, timeout=180)

def write_result(record, basename, result):
    record[f"{basename}_status"] = result.returncode
    record[f"{basename}_stdout_bytes"] = len(result.stdout)
    record[f"{basename}_stderr"] = result.stderr.decode(errors="replace")

def input_for(field_type, count, placement, spelling):
    aliases = ("rate", "value", "mode")
    field_name = aliases[spelling]
    if field_type == "bool":
        definitions = ("    let initial = usize(4) < usize(1);\n"
                       "    let incoming = usize(1) < usize(4);\n")
    else:
        first, second = (12, 67) if field_type == "u8" else (513, 701)
        definitions = f"    let initial = {field_type}({first});\n    let incoming = {field_type}({second});\n"
    extras = [("marker", "u8", "u8(91)"), ("serial", "usize", "usize(307)"),
              ("tag", "u8", "u8(37)")][:count - 1]
    fields = [(field_name, field_type, "initial"), *extras]
    if spelling == 1 and count >= 2:
        fields = [*extras, fields[0]]
    decl = ", ".join(f"{name}: {kind}" for name, kind, _ in fields)
    order = list(reversed(fields)) if spelling == 2 else fields
    init = ", ".join(f"{name}: {val}" for name, _, val in order)
    result_decl = ", ".join([f"previous: {field_type}", f"current: {field_type}",
                             *(f"{name}: {kind}" for name, kind, _ in extras)])
    result_init = ", ".join(["previous: displaced", f"current: dial@{field_name}",
                             *(f"{name}: dial@{name}" for name, _, _ in extras)])
    decoration = "usize(1) < usize(4);"
    helper = "\n".join([
        "fn sample(choose: bool) -> Sample {", definitions.rstrip(),
        f"    let dial = Dial {{ {init} }};",
        "    let displaced = if (choose) {",
        *([f"        {decoration}"] if placement == 1 else []),
        f"        loan_write(dial@{field_name}) {{ |slot|",
        *([f"            {decoration}"] if placement == 2 else []),
        "            replace(slot, incoming)",
        "        }",
        "    } else {",
        f"        dial@{field_name}",
        "    };",
        f"    Sample {{ {result_init} }}",
        "}",
    ])
    decls = f"struct Dial {{ {decl} }}\nstruct Sample {{ {result_decl} }}"
    groups = [helper, decls] if spelling == 2 else [decls, helper]
    groups.append("""fn main() -> unit {
    let yes = usize(1) < usize(4);
    let no = usize(4) < usize(1);
    let changed = sample(yes);
    let kept = sample(no);
    changed;
    kept;
    unit
}""")
    return "\n\n".join(groups) + "\n"

actual = run("git", "rev-parse", "HEAD")
assert actual.stdout.decode().strip() == pin
assert not run("git", "status", "--porcelain").stdout
scratch = evidence / "pairwise"
scratch.mkdir(exist_ok=True)
indices = [(i, j, (i + j) % 3, (i + 2*j) % 3) for i, j in itertools.product(range(3), repeat=2)]
assert all(len({(row[a], row[b]) for row in indices}) == 9
           for a, b in itertools.combinations(range(4), 2))
with tempfile.TemporaryDirectory(prefix="newlang-p2177-pairwise-") as temporary:
    build = pathlib.Path(temporary) / "build"
    for label, args in (
        ("configure", (cmake, "-S", str(source), "-B", str(build), "-DCMAKE_BUILD_TYPE=Release",
                       "-DNEWLANG_FRONTEND_ONLY=ON", "-DBUILD_TESTING=OFF")),
        ("build", (cmake, "--build", str(build), "--target", "newlangc", "--parallel", "4")),
    ):
        result = run(*args)
        (scratch / (label + ".stdout")).write_bytes(result.stdout)
        (scratch / (label + ".stderr")).write_bytes(result.stderr)
        result.check_returncode()
    compiler = str(build / "newlangc")
    assert hashlib.sha256(pathlib.Path(compiler).read_bytes()).hexdigest() == (evidence / "compiler-sha256.txt").read_text().strip()
    records = []
    for index, (i, j, a, n) in enumerate(indices, 1):
        field_type = ("u8", "usize", "bool")[i]
        count = (1, 2, 4)[j]
        text = input_for(field_type, count, a, n)
        path = scratch / (f"L{index}.nl")
        path.write_text(text)
        rec = dict(case=f"L{index}", span_axes=(field_type, count, a, n), source_bytes=path.stat().st_size,
                   source_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        write_result(rec, "check", run(compiler, "--check", str(path)))
        write_result(rec, "c17", run(compiler, str(path)))
        records.append(rec)
        print(rec["case"],rec["span_axes"],rec["check_status"],rec["c17_status"],rec["c17_stdout_bytes"],
              rec["check_stderr"].strip(),flush=True)
    (scratch / "manifest.json").write_text(json.dumps(records, indent=2) + "\n")
