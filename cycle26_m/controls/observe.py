#!/usr/bin/env python3
"""Measure the fixed frontend on the published sources and the role controls."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("compiler", type=Path)
args = parser.parse_args()
compiler = args.compiler.resolve(strict=True)
base = Path(__file__).resolve().parent
compiler_sha = hashlib.sha256(compiler.read_bytes()).hexdigest()
expected_sha = "71e9b438410046dd2a530d12afa66e341273716e5fd7181b48eab42d95ec7c6a"
if compiler_sha != expected_sha:
    parser.error(f"compiler SHA-256 {compiler_sha} differs from {expected_sha}")

run_dir = base / "observed"
run_dir.mkdir(exist_ok=True)
generated = run_dir / "c17"
generated.mkdir(exist_ok=True)
records = {}
published = [*base.glob("originals/**/*.nl"), *base.glob("originals/**/*.pank")]
controls = [*base.glob("cases/*.pank"), *base.glob("modular/*.pank")]
control_paths = set(controls)
for source in sorted(published + controls):
    key = str(source.relative_to(base))
    check = subprocess.run([str(compiler), "--check", key], cwd=base,
                           capture_output=True, text=True, timeout=60)
    record = {"check": {"exit": check.returncode, "stdout": check.stdout, "stderr": check.stderr}}
    if source in control_paths and check.returncode == 0:
        output = str((generated / source.with_suffix(".c").name).relative_to(base))
        c17 = subprocess.run([str(compiler), "--emit-c17-to", output, key], cwd=base,
                             capture_output=True, text=True, timeout=60)
        record["c17"] = {"exit": c17.returncode, "stdout": c17.stdout, "stderr": c17.stderr}
    records[key] = record
    checks = ", ".join(f"{name}={status['exit']}" for name, status in record.items())
    print(key, checks, flush=True)
(run_dir / "checks.json").write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n",
                                    encoding="utf-8")
