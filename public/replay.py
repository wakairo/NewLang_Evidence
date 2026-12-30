#!/usr/bin/env python3
"""Report public normal-entry outcomes against fixed inputs; do not pool private R."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
CODE = re.compile(r"error\([^)]*\)\[([^]\n]+)\]")
SENTINEL = b"existing intended destination\n"

def run(args):
    return subprocess.run(args, capture_output=True, text=True, timeout=30)

def first_code(process):
    match = CODE.search(process.stderr)
    return match[1] if match else "-"

def observe(compiler, source, work):
    output = work / "unit.c"
    output.write_bytes(SENTINEL)
    check = run([compiler, "--check", source])
    c17 = run([compiler, "--emit-c17-to", output, source])
    data = output.read_bytes()
    if c17.returncode:
        assert data == SENTINEL, source.name
        missing = work / "no-unit.c"
        second = run([compiler, "--emit-c17-to", missing, source])
        assert first_code(second) == first_code(c17) and not missing.exists(), source.name
        native, fingerprint, protected = "-", "-", "both"
    else:
        assert data != SENTINEL, source.name
        program = work / "program"
        compiled = run(["gcc-14", "-std=c17", "-pedantic-errors", "-O0", output, "-o", program])
        if compiled.returncode:
            native = "C17-build:" + str(compiled.returncode)
        else:
            execution = run([program])
            native = str(execution.returncode)
        fingerprint, protected = sha256(data).hexdigest(), "-"
    return check.returncode, first_code(check), c17.returncode, first_code(c17), native, protected, fingerprint

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=lambda p: Path(p).resolve())
    args = parser.parse_args()
    print("input", "check", "check-code", "c17", "c17-code", "native", "refused-output", "generated-sha256", sep="\t")
    with tempfile.TemporaryDirectory() as directory:
        for source in sorted((ROOT / "inputs").glob("*.nl")):
            work = Path(directory) / source.stem
            work.mkdir()
            print(source.stem, *observe(args.compiler, source, work), sep="\t")

if __name__ == "__main__":
    main()
