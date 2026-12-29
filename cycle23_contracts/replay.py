#!/usr/bin/env python3
"""Run cycle 23 Track M source contrasts with a supplied newlangc build."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

CASES = (
    ("ownership_contract.nl", "check"),
    ("direct_fact.nl", "check"),
    ("exchange_contract.nl", "check"),
    ("conditional_result.nl", "check"),
    ("written_guard.nl", "check"),
    ("written_assert.nl", "check"),
    ("written_assert.nl", "assume"),
    ("caller_fact_only.nl", "check"),
    ("deposit_decl_only.nl", "check"),
    ("deposit_inline.nl", "check"),
    ("deposit_complete.nl", "check"),
    ("rebuilt_owner.nl", "check"),
    ("borrowed_owner.nl", "check"),
    ("forwarded_owner.nl", "check"),
    ("unchanged_owner.nl", "check"),
    ("S30_original.pank", "check"),
    ("S30_guard64.nl", "check"),
    ("S30_guard_only64.nl", "check"),
    ("S30_bind_only.nl", "check"),
)
AUDIT = ("ownership_contract.nl", "direct_fact.nl", "exchange_contract.nl", "written_guard.nl")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def call(log_name, args, directory):
    result = subprocess.run(args, cwd=directory, capture_output=True, timeout=40)
    (directory / f"{log_name}.stdout").write_bytes(result.stdout)
    (directory / f"{log_name}.stderr").write_bytes(result.stderr)
    return result.returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=Path)
    parser.add_argument("--cc", default="gcc-14")
    parser.add_argument("--output", type=Path, default=Path("results"))
    args = parser.parse_args()
    compiler = args.compiler.resolve()
    cases = Path(__file__).resolve().parent / "cases"
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    print(f"compiler sha256 {digest(compiler)}")
    report = []
    for filename, mode in CASES:
        source = cases / filename
        key = f"{source.stem}-{mode}"
        flags = [str(compiler), f"--contracts={mode}"]
        row = {"case": filename, "mode": mode, "source_sha256": digest(source)}
        row["check"] = call(f"{key}.check", [*flags, "--check", str(source)], output)
        if row["check"] == 0:
            c_file = f"{key}.c"
            row["emit"] = call(f"{key}.emit", [*flags, "--emit-c17-to", c_file, str(source)], output)
            if row["emit"] == 0:
                for level in (0, 2):
                    image = f"{key}-O{level}"
                    compile_args = [args.cc, "-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-Werror",
                                    f"-O{level}", c_file, "-o", image]
                    row[f"gcc-O{level}"] = call(f"{key}.gcc-O{level}", compile_args, output)
                    if row[f"gcc-O{level}"] == 0:
                        row[f"native-O{level}"] = call(f"{key}.native-O{level}", [f"./{image}"], output)
        if mode == "check" and filename in AUDIT:
            audit_name = f"{key}.audit"
            row["audit"] = call(audit_name, [*flags, "--audit-summaries", str(source)], output)
        print(json.dumps(row, sort_keys=True))
        report.append(row)
    (output / "report.json").write_text(json.dumps(
        {"compiler_sha256": digest(compiler), "compiler": compiler.name, "cases": report},
        indent=2, sort_keys=True,
    ) + "\n")


if __name__ == "__main__":
    main()
