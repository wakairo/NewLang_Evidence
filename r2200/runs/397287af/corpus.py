from hashlib import sha256
from pathlib import Path
import re
import subprocess

root = Path("final397-evidence")
matrix = root / "matrix"
matrix.mkdir()
compiler = "./final397-r-build/newlangc"
owned_api = "./final397-evidence/observe-owned"

def command(arguments, directory, label, output=None):
    result = subprocess.run(arguments, capture_output=True)
    (output or directory / f"{label}.stdout").write_bytes(result.stdout)
    (directory / f"{label}.stderr").write_bytes(result.stderr)
    (directory / f"{label}.exit").write_text(str(result.returncode) + "\n")
    return result

def digest(source):
    return sha256(source.read_bytes()).hexdigest()

def first_code(stderr):
    match = re.search(rb"\[([A-Z0-9-]+)\]", stderr)
    return match.group(1).decode() if match else "no-code"

bool_sources = Path("independent-calibration")
original_sources = Path("independent-first")
raw_sources = Path("independent-raw-calibration")
bool_records = {Path(row.split("\t")[0]).stem: row.split("\t")[6] for row in (bool_sources / "DERIVATION.tsv").read_text().splitlines() if row.startswith("source/")}
original_records = {Path(row.split()[2]).stem: row.split()[0] for row in (original_sources / "MANIFEST.txt").read_text().splitlines()[1:] if row.split()[2].startswith("source/")}
raw_records = {Path(row.split("\t")[0]).stem: row.split("\t")[4] for row in (raw_sources / "DERIVATION.tsv").read_text().splitlines() if row.startswith("source/")}
order = ("n2-raw", "n2-typed", "r1-then", "r1-else", "r0", "lt-same", "shape")
positives = ["lt-same-preif-copy-move-true"] + [stem + "-" + flag for stem in order for flag in ("true", "false")] + ["lt-same-rebind-false"]
for name in positives:
    if name == "lt-same-preif-copy-move-true":
        source = Path("successor-evidence/lt-preif") / (name + ".nl")
        expected_digest = "f3afa9cc813ea48cbceae150d83764089308fd5f45f84c81f1f04dbb7f23ee50"
    elif name == "lt-same-rebind-false":
        source = Path("successor-evidence/lt-rebind") / (name + ".nl")
        expected_digest = "e83e82254f2e993985141ea654ec8a1e72360d56121c33fb625e5fe7fb53e2d2"
    else:
        source = bool_sources / "source" / (name + ".nl")
        expected_digest = bool_records[name]
    assert digest(source) == expected_digest
    case = matrix / name
    case.mkdir()
    result = command([compiler, "--check", source], case, "check")
    if result.returncode != 0 or result.stdout or result.stderr:
        raise SystemExit(f"STOP {name} positive CHECK={result.returncode} {first_code(result.stderr)}")
    emitted = case / "ordinary.c"
    result = command([compiler, source], case, "emit", emitted)
    if result.returncode != 0 or not result.stdout or result.stderr:
        raise SystemExit(f"STOP {name} positive C17={result.returncode} {first_code(result.stderr)}")
    (case / "ordinary.sha256").write_text(digest(emitted) + "\n")
    if name == "lt-same-preif-copy-move-true":
        assert emitted.read_bytes() == (root / "first-preif/stdout.stdout").read_bytes()

    result = command([owned_api, source, emitted], case, "owned")
    if result.returncode != 0 or result.stderr:
        raise SystemExit(f"STOP {name} public owned: {result.stderr.decode().strip()}")
    rows = [line for line in result.stdout.decode().splitlines() if line.startswith("IF ")]
    normal, terminal, count = (0, 1, 0) if name.startswith("r0-") else (1, 0, 1) if name.startswith("r1-") else (2, 0, 1)
    assert len(rows) == 2 and all(f"normal={normal} " in row and f"terminal={terminal} results={count} " in row and "qualified=1" in row for row in rows), (name, rows)
    print(f"{name}: CHECK/C17/public owned same bytes; normal/terminal/result={normal}/{terminal}/{count}", flush=True)

negative_sources = [
    ("original-bare-bool", original_sources, "n2-raw-true", original_records, "P3-UNKNOWN-BINDING"),
    ("evidence-output-check-negative", original_sources, "evidence-output-check-negative", original_records, "P13-IF-CONDITION"),
    ("original-cross-origin", original_sources, "neg-raw-cross-origin", original_records, "P5-DUPLICATE-BINDING"),
    ("original-no-full-claim", original_sources, "neg-raw-no-full-claim", original_records, "P5-DUPLICATE-BINDING"),
    ("scoped-cross-origin", raw_sources, "neg-raw-cross-origin", raw_records, "P4-ALLOCATION-MISMATCH"),
    ("scoped-no-full-claim", raw_sources, "neg-raw-no-full-claim", raw_records, "P3-TYPE-MISMATCH"),
]
for name, old in (
    ("neg-join-availability", "P6-AVAILABILITY-JOIN"),
    ("neg-exit-consumed", "P3-USE-AFTER-CONSUME"),
    ("neg-exit-normal-available", "P13-JOIN-PRECISION"),
    ("neg-exit-return-available", "P5-SCOPE-OBLIGATION"),
    ("neg-exit-scope", "P8-EXIT-DEPENDENCY"),
):
    negative_sources.append((name, bool_sources, name, bool_records, old))
for name, folder, filename, records, prior_code in negative_sources:
    source = folder / "source" / (filename + ".nl")
    assert digest(source) == records[filename]
    case = matrix / name
    case.mkdir()
    result = command([compiler, "--check", source], case, "check")
    actual_code = first_code(result.stderr)
    print(f"{name}: CHECK {result.returncode}, stdout {len(result.stdout)}, {actual_code} (prior {prior_code})", flush=True)
    if result.returncode != 3 or result.stdout:
        raise SystemExit("STOP: unexpected negative CHECK status or output")

evidence = matrix / "evidence-output-check-negative"
source = original_sources / "source/evidence-output-check-negative.nl"
sentinel = b"independent R successor output-preservation sentinel\n"
prior = evidence / "existing.c"
absent = evidence / "absent.c"
prior.write_bytes(sentinel)
assert not absent.exists() and not absent.is_symlink()
for label, arguments in (
    ("named-existing", [compiler, "--emit-c17-to", prior, source]),
    ("named-absent", [compiler, "--emit-c17-to", absent, source]),
    ("plain-output", [compiler, source]),
):
    result = command(arguments, evidence, label)
    assert result.returncode == 3 and result.stdout == b""
    assert first_code(result.stderr) == "P13-IF-CONDITION"
assert prior.read_bytes() == sentinel and not absent.exists() and not absent.is_symlink()
print("OUTPUT: P13-IF-CONDITION, existing sentinel intact, absent path absent, no stdout through any sink", flush=True)
