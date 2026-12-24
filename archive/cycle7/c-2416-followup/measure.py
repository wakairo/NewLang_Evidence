#!/usr/bin/env python3
"""Measure public #2416 controls on a fixed compiler and verify C17 execution."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
SIZES = {
    "S1x": (1, 4), "S1o-direct": (1, 4), "S1o-order": (1, 4),
    "S1o-sametype": (4, 4), "S1v-same-size-different-type": (4, 4),
    "S2x": (), "S2o-wildcard": (), "S2o-copy": (),
}
SCENARIOS = ((0, False), (1, False), (2, False), (1, True))


def sha(contents):
    return hashlib.sha256(contents).hexdigest()


def command(arguments, env=None):
    return subprocess.run(arguments, capture_output=True, env=env, timeout=75)


def describe(result):
    diagnostic = re.search(rb"error\([^)]+\)\[([^]]+)\]", result.stderr)
    return {"exit": result.returncode, "diagnostic": diagnostic[1].decode() if diagnostic else None,
            "stdout_bytes": len(result.stdout), "stderr": result.stderr.decode(errors="replace")}


def trace(sizes, failure, later):
    expected = []
    for index, size in enumerate(sizes, 1):
        if failure and (index == failure or (later and index > failure)):
            expected.append(f"N{index}:{size}")
        else:
            expected.extend((f"A{index}:{size}", f"F{index}:{size}"))
    return " ".join(expected)


def execute_native(c17, sizes, hosts):
    records = []
    for flavor, host in hosts.items():
        for opt in ("-O0", "-O2"):
            binary = c17.with_suffix(f".{flavor}{opt}")
            build = command([host, "-std=c17", "-Wall", "-Wextra", "-Werror", "-pedantic-errors",
                             opt, "-fno-builtin-malloc", "-fno-builtin-free", c17,
                             ROOT / "trace-with-sizes.c", "-Wl,--wrap=malloc,--wrap=free", "-o", binary])
            assert build.returncode == 0, describe(build)
            for failure, later in SCENARIOS:
                env = dict(os.environ, P2429_FAIL=str(failure), P2429_LATER=str(int(later)))
                result = command([binary], env)
                actual = result.stdout.decode().strip()
                assert result.returncode == 0 and not result.stderr and actual == trace(sizes, failure, later), (
                    c17.name, flavor, opt, failure, later, describe(result), actual
                )
                records.append({"host": flavor, "opt": opt, "fail": failure, "later": later, "trace": actual})
    return records


def measure(compiler, profile, hosts, temporary):
    rows = {}
    for name, sizes in SIZES.items():
        source = ROOT / "inputs" / f"{name}.nl"
        checked = command([compiler, "--check", source])
        row = {"source_sha256": sha(source.read_bytes()), "check": describe(checked)}
        rows[name] = row
        if profile == "main-tree" and name == "S2x":
            assert checked.returncode == 3 and row["check"]["diagnostic"] == "SUM-BORROWED-MATCH-PROFILE", row
            continue
        assert checked.returncode == 0 and not checked.stderr, row
        emitted = command([compiler, "--contracts=check", source])
        c17 = temporary / f"{name}.c"
        sentinel = b"Existing output\n"
        c17.write_bytes(sentinel)
        named = command([compiler, "--contracts=check", "--emit-c17-to", c17, source])
        row.update(emit=describe(emitted), named_emit=describe(named))
        if profile != "candidate" and name in ("S1x", "S1v-same-size-different-type"):
            assert emitted.returncode == named.returncode == 4, row
            assert row["emit"]["diagnostic"] == row["named_emit"]["diagnostic"] == "V1-BACKEND-UNSUPPORTED", row
            assert not emitted.stdout and not named.stdout and c17.read_bytes() == sentinel, row
            row["existing_output_preserved"] = True
            continue
        assert emitted.returncode == named.returncode == 0 and not emitted.stderr and not named.stderr, row
        assert emitted.stdout and not named.stdout and c17.read_bytes() == emitted.stdout, row
        row["c17_sha256"] = sha(emitted.stdout)
        row["native"] = execute_native(c17, sizes, hosts)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=("main-tree", "borrowed-private", "candidate"))
    parser.add_argument("compiler", type=Path)
    parser.add_argument("gcc", type=Path)
    parser.add_argument("clang", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    compiler = args.compiler.resolve(strict=True)
    hosts = {"gcc": args.gcc, "clang": args.clang}
    binary_sha = sha(compiler.read_bytes())
    with tempfile.TemporaryDirectory(prefix="newlang-2416-c-") as temporary:
        cases = measure(compiler, args.profile, hosts, Path(temporary))
    assert sha(compiler.read_bytes()) == binary_sha, "Compiler changed during measurement"
    report = {"profile": args.profile, "compiler": str(compiler), "compiler_sha256": binary_sha,
              "hosts": {name: command([path, "--version"]).stdout.decode().splitlines()[0]
                        for name, path in hosts.items()}, "cases": cases,
              "native_observations": sum(len(row.get("native", ())) for row in cases.values())}
    with args.report.open("x") as output:
        json.dump(report, output, indent=2)
        output.write("\n")
    print(f"{args.profile}: {len(cases)} controls, {report['native_observations']} native observations")


if __name__ == "__main__":
    main()
