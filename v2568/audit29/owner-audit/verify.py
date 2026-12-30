"""Run the owner adoption pilot without any API use."""
import argparse
from collections import Counter
from pathlib import Path
import json
import os
import re
import subprocess
import sys
import time

sys.dont_write_bytecode = True
from oracle import assert_trace, cases, expected, fault_positions

HERE = Path(__file__).resolve().parent
GCC = ["gcc-14", "-std=c17", "-pedantic-errors", "-Wall", "-Wextra", "-fno-builtin"]
SAN = ["-O1", "-fsanitize=address,undefined", "-fno-sanitize-recover=all", "-fno-omit-frame-pointer",
       "-fno-pie", "-no-pie"]
WRAP = ["-Wl,--wrap=calloc,--wrap=free"]
ROOTS = ["baseline", *(f"variants/{i:02}" for i in range(1, 5)), "static-control"]


def invoke(command, env=None):
    return subprocess.run(command, text=True, capture_output=True, env=env, timeout=90)


def build(command, directory, tag):
    started = time.monotonic()
    result = invoke(command)
    elapsed_ms = round((time.monotonic() - started) * 1000, 3)
    (directory / f"{tag}.log").write_text(result.stdout + result.stderr)
    state = {"exit": result.returncode, "elapsed_ms": elapsed_ms, "warning_count": len(re.findall(r"(?m)^.*warning:", result.stderr))}
    pattern = r"\[([A-Z][A-Z0-9-]+)\]" if tag.startswith("pank") else r"\[-W(?:error=)?([\w-]+)\]"
    state["diagnostics"] = sorted(set(re.findall(pattern, result.stderr)))
    return state


def trial(binary, phase, case, failure, env):
    truth = expected(phase, case, failure)
    process = invoke([binary, str(failure), case.commands.hex(), case.initial_output.hex()], env)
    if process.returncode:
        return "sanitizer or driver exit"
    observed = json.loads(process.stdout)
    if observed["status"] != truth.status:
        return "outer status"
    if not observed["input_matches"] or not observed["guards_match"]:
        return "input or guard"
    if observed["outstanding"]:
        return "live allocation"
    if observed["results"] != truth.results.hex():
        return "result bytes"
    try:
        assert_trace(truth.trace, observed["trace"])
    except AssertionError:
        return "ownership trace"
    return None


def execute(binary, phase):
    started = time.monotonic()
    all_cases = cases(phase)
    env = dict(os.environ, ASAN_OPTIONS="detect_leaks=1:halt_on_error=1", UBSAN_OPTIONS="halt_on_error=1")
    failures = Counter()
    total = 0
    first = None
    for case in all_cases:
        for failure in fault_positions(phase, case):
            total += 1
            bad = trial(binary, phase, case, failure, env)
            if bad:
                failures[bad] += 1
                first = first or {"sequence": case.name, "allocation_failure": failure, "reason": bad}
    return {"total": total, "passed": total - sum(failures.values()),
            "failures": dict(failures), "first_failure": first,
            "elapsed_ms": round((time.monotonic() - started)*1000,3)}


def one(compiler, arm, source_set, output):
    suffix = "c" if arm == "C" else "nl"
    row = {}
    folder = output / (source_set.replace("/", "-") + "-" + arm)
    folder.mkdir()
    source = HERE / source_set / f"store.{suffix}"
    unit = source
    if arm == "Pank":
        row["check"] = build([compiler, "--check", source], folder, "pank-check")
        row["emit"] = build([compiler, "--contracts=check", "--emit-c-library", folder/"port", source],
                            folder, "pank-emit")
        if row["emit"]["exit"] != 0:
            return row
        unit = folder/"port.c"
        row["emitted_assert_paths"] = unit.read_text().count("NewLang: assertion failed")
    row["analyzer"] = build([*GCC, "-O0", "-fanalyzer", "-c", unit, "-o", folder/"analyzed.o"],
                            folder, "analyzer")
    for name, flags in (("strict", ["-O2"]), ("sanitizers", SAN)):
        phase = "before" if source_set == "baseline" else "after"
        binary = folder / f"run-{name}"
        row[f"{name}_build"] = build([*GCC, "-Werror", *flags, unit, HERE/"check_driver.c",
                                     *WRAP, "-o", binary], folder, f"build-{name}")
        if row[f"{name}_build"]["exit"] == 0:
            row[name] = execute(binary, phase)
    return row


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("compiler", type=lambda text: Path(text).resolve())
    p.add_argument("output", type=lambda text: Path(text).resolve())
    a = p.parse_args()
    a.output.mkdir()
    result = {}
    for source_set in ROOTS:
        for arm in ("C", "Pank"):
            row = one(a.compiler, arm, source_set, a.output)
            result[f"{source_set}:{arm}"] = row
            checks = {k: v.get("passed", v.get("exit")) for k,v in row.items() if isinstance(v,dict)}
            print(source_set, arm, checks, flush=True)
            (a.output/"observations.json").write_text(json.dumps(result,indent=2)+"\n")


if __name__ == "__main__":
    main()
