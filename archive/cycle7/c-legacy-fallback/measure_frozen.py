#!/usr/bin/env python3
"""Measure the existing cycle 7 reconstruction without changing its records."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess


DIAGNOSTIC = re.compile(rb"error\(([^)]+)\)\[([^\]]+)\]")
SOURCE_ASSERTION = re.compile(rb"\bassert\s*\(")
STAGES = ("check", "emit", "host", "native")
CLASSIFICATIONS = {"safe", "check-reject", "oracle-cap"}
GCC_OPTIONS = ("-std=c17", "-pedantic-errors", "-O0")


def digest(contents):
    return hashlib.sha256(contents).hexdigest()


def read_table(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_table(path, rows, columns):
    with path.open("x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, columns, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def verify_inventory(root, manifest, previous):
    if len(manifest) != 4000 or len(previous) != len(manifest):
        raise ValueError("Expected 4,000 records in both original tables")
    source_paths = set()
    source_hashes = set()
    assertion_counts = {}
    for ordinal, (row, prior) in enumerate(zip(manifest, previous, strict=True), 1):
        seed = str(69999 + ordinal)
        if row["seed"] != seed or row["ordinal"] != str(ordinal):
            raise ValueError(f"Original order differs at row {ordinal}")
        for column in ("ordinal", "seed", "expected", "oracle_kinds"):
            if row[column] != prior[column]:
                raise ValueError(f"Original metadata differs at row {ordinal}: {column}")
        expected = row["expected"]
        if expected not in CLASSIFICATIONS:
            raise ValueError(f"Unknown classification at row {ordinal}")
        if expected == "oracle-cap":
            if any(row[column] for column in ("source_path", "source_bytes", "source_sha256")):
                raise ValueError(f"Unexpected source for unavailable row {ordinal}")
            continue
        relative = Path("corpus", f"{seed}.nl")
        if row["source_path"] != relative.as_posix() or (root / relative).is_symlink():
            raise ValueError(f"Source path differs at row {ordinal}")
        contents = (root / relative).read_bytes()
        if len(contents) != int(row["source_bytes"]) or digest(contents) != row["source_sha256"]:
            raise ValueError(f"Source bytes differ at row {ordinal}")
        source_paths.add(relative)
        source_hashes.add(row["source_sha256"])
        if expected == "safe":
            declared = json.loads(row["native_assertions"])
            if not isinstance(declared, dict) or len(SOURCE_ASSERTION.findall(contents)) != len(declared):
                raise ValueError(f"Runtime assertion count differs at row {ordinal}")
            assertion_counts[seed] = len(declared)
        elif prior["check_rc"] != "3" or not row["expected_check_codes"]:
            raise ValueError(f"Previously recorded CHECK rejection missing for row {ordinal}")
    if {p.relative_to(root) for p in (root / "corpus").glob("*.nl")} != source_paths:
        raise ValueError("Original source inventory differs from the manifest")
    return source_paths, source_hashes, assertion_counts


def invoke(stage, args, timeout, run, seed, result, env):
    try:
        child = subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True,
                               timeout=timeout, env=env, cwd=run)
        code, stdout, stderr = child.returncode, child.stdout, child.stderr
    except subprocess.TimeoutExpired as error:
        code, stdout, stderr = "timeout", error.stdout or b"", error.stderr or b""
    result[f"{stage}_rc"] = str(code)
    diagnostic = DIAGNOSTIC.search(stderr)
    if diagnostic:
        result[f"{stage}_kind"], result[f"{stage}_diag"] = (
            item.decode("ascii", errors="replace") for item in diagnostic.groups()
        )
    if stdout and (stage != "emit" or code != 0):
        (run / "logs" / f"{seed}.{stage}.stdout").write_bytes(stdout)
    if stderr:
        (run / "logs" / f"{seed}.{stage}.stderr").write_bytes(stderr)
    return code, stdout


def measure(row, root, compiler, gcc, run, assertions, env):
    seed = row["seed"]
    expected = row["expected"]
    result = {key: row[key] for key in ("ordinal", "seed", "expected", "oracle_kinds")}
    result["outcome"] = expected
    for stage in STAGES:
        for column in ("rc", "kind", "diag"):
            result[f"{stage}_{column}"] = ""
    result["source_sha256"] = row["source_sha256"]
    result["assertions_in_positive_source"] = str(assertions[seed]) if seed in assertions else ""
    result["emitted_c17_sha256"] = ""
    if expected == "oracle-cap":
        return result

    source = root / row["source_path"]
    code, _ = invoke("check", [compiler, "--check", source], 12, run, seed, result, env)
    if expected == "check-reject":
        diagnostic = result["check_diag"]
        if code == 0:
            result["outcome"] = "negative-check-accepted"
        elif code != 3 or not diagnostic:
            result["outcome"] = "negative-check-process-error"
        elif diagnostic in row["expected_check_codes"].split("+"):
            result["outcome"] = "negative-intended-diagnostic"
        else:
            result["outcome"] = "negative-other-diagnostic"
        return result

    if code != 0:
        result["outcome"] = "positive-check-stop"
        return result
    code, emitted = invoke("emit", [compiler, "--contracts=check", source], 12,
                           run, seed, result, env)
    if code != 0 or not emitted:
        result["outcome"] = "positive-emit-stop"
        return result
    c17 = run / "c17" / f"{seed}.c"
    executable = run / "native" / seed
    c17.write_bytes(emitted)
    result["emitted_c17_sha256"] = digest(emitted)
    code, _ = invoke("host", [gcc, *GCC_OPTIONS, c17, "-o", executable], 45,
                     run, seed, result, env)
    if code != 0:
        result["outcome"] = "positive-host-stop"
        return result
    code, _ = invoke("native", [executable], 12, run, seed, result, env)
    result["outcome"] = "positive-native-pass" if code == 0 else "positive-native-failure"
    return result


def compare(previous, current):
    keys = ("outcome", *(f"{stage}_{field}" for stage in STAGES
                        for field in ("rc", "kind", "diag")))
    columns = ("ordinal", "seed", "expected", "field", "prior", "current")
    differences = []
    for prior, row in zip(previous, current, strict=True):
        details = {key: row[key] for key in columns[:3]}
        for key in keys:
            if row[key] != prior[key]:
                differences.append({**details, "field": key, "prior": prior[key], "current": row[key]})
    return differences, columns


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_root", type=Path)
    parser.add_argument("compiler", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--gcc", default="/usr/bin/gcc-14")
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    root, compiler, run = (path.resolve() for path in (args.source_root, args.compiler, args.output))
    if run.is_relative_to(root):
        parser.error("The output directory must be outside the frozen record directory")
    originals = ("manifest.tsv", "results.tsv", "generation.log", "baseline.log",
                 "baseline.py", "provenance/C_PREREVIEW.md", "provenance/fuzz56.py",
                 "provenance/B_SHA256SUMS")
    before = {name: digest((root / name).read_bytes()) for name in originals}
    manifest = read_table(root / "manifest.tsv")
    previous = read_table(root / "results.tsv")
    paths, hashes, assertions = verify_inventory(root, manifest, previous)
    binary_sha256 = digest(compiler.read_bytes())
    env = {key: value for key, value in os.environ.items() if not key.startswith("NL_PROTO_")}
    env["LC_ALL"] = "C"
    gcc_version = subprocess.check_output([args.gcc, "-dumpfullversion"], text=True).strip()
    print(f"Verified {len(manifest)} rows, {len(paths)} original sources, and {len(hashes)} unique source hashes",
          flush=True)
    run.mkdir(mode=0o700)
    for directory in ("logs", "c17", "native"):
        (run / directory).mkdir()
    with ThreadPoolExecutor(max_workers=args.workers) as workers:
        past = workers.map(lambda row: measure(row, root, compiler, args.gcc, run, assertions, env), manifest)
        current = list(past)
    write_table(run / "results.tsv", current, tuple(current[0]))
    differences, columns = compare(previous, current)
    write_table(run / "prior_b_differences.tsv", differences, columns)
    verify_inventory(root, manifest, previous)
    if any(digest((root / name).read_bytes()) != value for name, value in before.items()):
        raise ValueError("Original records changed during measurement")
    if digest(compiler.read_bytes()) != binary_sha256:
        raise ValueError("Compiler binary changed during measurement")
    passes = [row for row in current if row["outcome"] == "positive-native-pass"]
    summary = {
        "compiler": str(compiler),
        "compiler_sha256": binary_sha256,
        "gcc": args.gcc,
        "gcc_version": gcc_version,
        "gcc_options": GCC_OPTIONS,
        "manifest_rows": len(manifest),
        "source_files": len(paths),
        "distinct_source_hashes": len(hashes),
        "manifest_classifications": dict(Counter(row["expected"] for row in manifest)),
        "observed_outcomes": dict(Counter(row["outcome"] for row in current)),
        "native_pass_with_source_assertions": sum(assertions[row["seed"]] > 0 for row in passes),
        "source_assertions_in_native_passes": sum(assertions[row["seed"]] for row in passes),
        "native_pass_without_source_assertions": sum(assertions[row["seed"]] == 0 for row in passes),
        "check_diagnostics": [
            {"outcome": outcome, "kind": kind, "code": code, "count": count}
            for (outcome, kind, code), count in sorted(Counter(
                (row["outcome"], row["check_kind"], row["check_diag"])
                for row in current if row["check_diag"]
            ).items())
        ],
        "prior_b_difference_rows": len({item["seed"] for item in differences}),
        "prior_b_difference_fields": len(differences),
        "original_record_sha256": before,
    }
    (run / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
