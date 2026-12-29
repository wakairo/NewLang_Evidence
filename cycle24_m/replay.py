#!/usr/bin/env python3
"""Replay the fixed frontend checks recorded by Track M."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("compiler", type=Path)
args = parser.parse_args()
compiler = args.compiler.resolve(strict=True)
root = Path(__file__).resolve().parent
expected_sha = "347544c77e35798bfec10d65d5de298dc40c673097bbe84813f74076dfc6ecd7"
with compiler.open("rb") as binary:
    actual_sha = hashlib.file_digest(binary, "sha256").hexdigest()
if actual_sha != expected_sha:
    parser.error(f"compiler SHA-256 {actual_sha} does not match {expected_sha}")

expected = json.loads((root / "baseline-check.json").read_text(encoding="utf-8"))
mismatches = {}
for source, recorded in expected.items():
    result = subprocess.run(
        [str(compiler), "--check", source],
        cwd=root / "probes",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        timeout=30,
        check=False,
    )
    observed = {"exit": result.returncode, "diagnostics": result.stdout}
    if observed != recorded:
        mismatches[source] = {"expected": recorded, "observed": observed}

if mismatches:
    print(json.dumps(mismatches, ensure_ascii=False, indent=2))
    raise SystemExit(1)
print(f"{len(expected)} frontend checks reproduced")
