"""Compare the source entries and run positive pointer-slot oracles."""
import csv
import hashlib
import pathlib
import subprocess
import sys

BASE, CANDIDATE, *COMPILERS = sys.argv[1:]
ROOT = pathlib.Path(__file__).resolve().parent
POSITIVE = {
    "branch-return-slot",
    "disjoint-branch-slots",
    "history",
    "no-write-control",
    "overwrite-dangling-token",
    "read-only-control",
    "replace",
    "two-replacements",
    "two-independent-slots",
}
NEGATIVE = {
    "constant-unreachable-write": "P6-JOIN-PRECISION",
    "destination-is-not-the-pointee": "P3-WRITE-REF-REQUIRED",
    "distinct-call-paths": "P6-JOIN-PRECISION",
    "escape-slot-ref": "P8-EXIT-DEPENDENCY",
    "ptr-to-pointer-slot": "P3-POINTER-SLOT-POINTER-PROFILE",
    "read-old-dangling-token": "P3-STALE-POINTER",
    "wrong-slot-type": "P3-TYPE-MISMATCH",
    "wrong-slot-value": "P3-TYPE-MISMATCH",
}
OUT = ROOT / "results"
OUT.mkdir(exist_ok=False)
SENTINEL = b"named output remains intact\n"
rows = []


def run(command, label, directory):
    result = subprocess.run(
        command, check=False, capture_output=True, text=False, timeout=60
    )
    (directory / (label + ".stdout")).write_bytes(result.stdout)
    (directory / (label + ".stderr")).write_bytes(result.stderr)
    return result


def require(condition, detail):
    if not condition:
        raise RuntimeError(detail)


for version, compiler in (("baseline", BASE), ("candidate", CANDIDATE)):
    directory = OUT / version
    directory.mkdir()
    (directory / "compiler.sha256").write_text(
        hashlib.sha256(pathlib.Path(compiler).read_bytes()).hexdigest() + "\n"
    )
    for path in sorted((ROOT / "inputs").glob("*.nl")):
        case = path.stem
        generated = directory / (case + ".c")
        check = run([compiler, "--check", path], case + ".check", directory)
        emit = run(
            [compiler, "--emit-c17-to", generated, path], case + ".emit", directory
        )
        for entry, result in (("CHECK", check), ("C17", emit)):
            first_line = result.stderr.decode(errors="replace").splitlines()[:1]
            rows.append((version, case, entry, result.returncode, " ".join(first_line) or "-"))
        require(check.returncode == emit.returncode, (version, case, "entry mismatch"))
        if check.returncode:
            require(not generated.exists(), (version, case, "unexpected C output"))
            generated.write_bytes(SENTINEL)
            retained = run(
                [compiler, "--emit-c17-to", generated, path],
                case + ".existing-name",
                directory,
            )
            require(
                retained.returncode == check.returncode
                and generated.read_bytes() == SENTINEL,
                (version, case, "existing output changed"),
            )
            generated.unlink()
        if version == "baseline":
            require(
                check.returncode == (0 if case in {"no-write-control", "read-only-control"} else 3),
                (version, case, check.returncode),
            )
            continue
        if case in NEGATIVE:
            diagnostic = NEGATIVE[case].encode()
            require(
                check.returncode == 3
                and diagnostic in check.stderr
                and diagnostic in emit.stderr,
                (version, case, "diagnostic", check.stderr, emit.stderr),
            )
            continue
        require(case in POSITIVE and check.returncode == 0, (version, case, check.stderr))
        for cc in COMPILERS:
            cc_name = pathlib.Path(cc).name
            flags_by_name = {
                "O0": ["-O0"],
                "O2": ["-O2"],
                "asan-ubsan": [
                    "-O1", "-g", "-fno-pie", "-no-pie",
                    "-fsanitize=address,undefined", "-fno-sanitize-recover=all"
                ],
            }
            for mode, flags in flags_by_name.items():
                label = f"{case}.{cc_name}.{mode}"
                executable = directory / label
                compiled = run(
                    [cc, "-std=c17", "-pedantic-errors", *flags, generated, "-o", executable],
                    label + ".compile",
                    directory,
                )
                require(compiled.returncode == 0, (label, compiled.stderr))
                native = run([executable], label + ".native", directory)
                require(native.returncode == 0, (label, native.stderr))
                rows.append((version, case, f"{cc_name} {mode} native", 0, "-"))
                executable.unlink()
with (OUT / "status.tsv").open("w", newline="") as report:
    writer = csv.writer(report, delimiter="\t", lineterminator="\n")
    writer.writerow(("version", "case", "entry", "status", "diagnostic"))
    writer.writerows(rows)
