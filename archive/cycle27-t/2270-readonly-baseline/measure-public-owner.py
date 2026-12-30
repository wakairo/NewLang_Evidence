"""Observe ordinary compiler entry points on fixed, public owner inputs."""
from hashlib import sha256
import json
from pathlib import Path
import re
from subprocess import check_output, run
import sys
from time import perf_counter


BASE = "c7881021ab61c7154c15f9a3f8b850da4ad28a8e"
BINARY = "ab32d594624df938718b47aa0c70e0b37a13c70dbfb52cb3ecaad369a725879e"
SOURCE_ID = "de2c9222b163c588e3f8d582a9dd26a398fd4b88a25b6fd2b09969fa1623d9e1"
CASES = [(mask, f"tests/p2199/fixtures/{family}-{condition}.nl")
         for family, mask in (("R1-then", 1), ("R1-else", 2), ("R0", 3), ("N2-typed", 0))
         for condition in ("true", "false")]
CASES.append((None, "tests/p2557/holding/exact-native.nl"))

repo, compiler, output = map(lambda p: Path(p).resolve(), sys.argv[1:])
output.mkdir(parents=True, exist_ok=False)
assert sha256(compiler.read_bytes()).hexdigest() == BINARY
assert f"sha256:{SOURCE_ID}".encode() in compiler.read_bytes()


def measure(directory, key, command, display=None):
    start = perf_counter()
    result = run(command, cwd=directory, capture_output=True, timeout=45, check=False)
    elapsed = perf_counter() - start
    (directory / f"{key}.stdout").write_bytes(result.stdout)
    (directory / f"{key}.stderr").write_bytes(result.stderr)
    diagnostic = re.search(rb"\b[A-Z][A-Z0-9]+(?:-[A-Z0-9]+){1,}\b", result.stderr)
    return {"argv": display or [str(value) for value in command], "exit": result.returncode,
            "elapsed_s": round(elapsed, 6), "stdout_bytes": len(result.stdout),
            "stderr_bytes": len(result.stderr),
            "first_diagnostic_code": diagnostic.group().decode() if diagnostic else None}


rows = []
for mask, source_path in CASES:
    source = Path(source_path).name
    directory = output / Path(source).stem
    directory.mkdir()
    original = check_output(["git", "-C", str(repo), "show", f"{BASE}:{source_path}"])
    git_blob = check_output(["git", "-C", str(repo), "rev-parse", f"{BASE}:{source_path}"], text=True).strip()
    (directory / source).write_bytes(original)
    stages = {}
    for stage, args in (("check", ["--check", source]), ("positional", [source]),
                        ("named", ["--emit-c17-to", "program.c", source]),
                        ("trace", ["--trace-definition-proofs", source]),
                        ("audit", ["--audit-summaries", source])):
        stages[stage] = measure(directory, stage, [str(compiler), *args], ["newlangc", *args])
    c17 = directory / "program.c"
    named_bytes = c17.read_bytes() if c17.is_file() else None
    same_emission = named_bytes is not None and named_bytes == (directory / "positional.stdout").read_bytes()
    if all(stages[key]["exit"] == 0 for key in ("check", "positional", "named")) and same_emission:
        stages["c17-compile"] = measure(directory, "c17-compile",
            ["cc", "-std=c17", "-pedantic-errors", "-O0", "program.c", "-o", "native"])
        if stages["c17-compile"]["exit"] == 0:
            stages["native"] = measure(directory, "native", ["./native"])
    assert (directory / source).read_bytes() == original
    row = {"source": source_path, "git_blob": git_blob, "sha256": sha256(original).hexdigest(),
           "existing_view_return_mask": mask, "stages": stages,
           "named_c17_exists": named_bytes is not None,
           "c17_sha256": sha256(named_bytes).hexdigest() if named_bytes is not None else None,
           "named_and_positional_bytes_equal": same_emission}
    rows.append(row)
    print(json.dumps({"case": source, "statuses": {k: [v["exit"], v["first_diagnostic_code"]] for k,v in stages.items()},
           "same_emission": same_emission}, ensure_ascii=False), flush=True)

assert sha256(compiler.read_bytes()).hexdigest() == BINARY
(output / "results.json").write_text(json.dumps({
    "source_head": BASE, "compiler_sha256": BINARY, "source_identity_sha256": SOURCE_ID,
    "c_compiler": check_output(["cc", "--version"], text=True).splitlines()[0],
    "cases": rows,
}, indent=2, ensure_ascii=False) + "\n")
