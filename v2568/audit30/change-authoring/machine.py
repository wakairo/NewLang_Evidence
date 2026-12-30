"""Evaluate one authoring candidate without sending network requests."""
import argparse
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess

from guard_oracle import BASE_PATH, base, expected, trials
from reference import BASENAMES, reference

GCC = ["gcc-14", "-std=c17", "-pedantic-errors", "-Wall", "-Wextra", "-Werror", "-fno-builtin"]
SANITIZERS = ["-O1", "-fsanitize=address,undefined", "-fno-sanitize-recover=all",
              "-fno-omit-frame-pointer", "-fno-pie", "-no-pie"]
LINK = [BASE_PATH/"rig/driver.c", "-Wl,--wrap=calloc,--wrap=free"]
ENVIRONMENT = dict(os.environ, ASAN_OPTIONS="detect_leaks=1:halt_on_error=1",
                   UBSAN_OPTIONS="halt_on_error=1")
DRIVER_FIELDS = {"status", "input_matches", "guards_match", "outstanding", "results", "trace"}


def run(command, timeout):
    try:
        process = subprocess.run(command, capture_output=True, text=True, errors="replace",
                                 timeout=timeout, env=ENVIRONMENT)
        return process.stdout, process.stderr, process.returncode, None
    except subprocess.TimeoutExpired:
        return "", "", None, "time_limit"


def build(command, directory, label):
    stdout, stderr, code, problem = run(command, 120)
    (directory/f"{label}.log").write_text(stdout + stderr)
    return {"return_code":code, "state":problem or ("passed" if code==0 else "rejected"),
            "warning_count":len(re.findall(r"warning:", stderr))}


def compare_one(executable, name, commands, initial, failure, level):
    stdout, stderr, code, problem = run([executable,str(failure),commands.hex(),initial.hex()], 10)
    if problem or code != 0:
        return [problem or ("sanitizer" if "Sanitizer" in stderr or "runtime error:" in stderr else "driver_failed")], None
    try:
        actual = json.loads(stdout)
        if not isinstance(actual, dict) or not DRIVER_FIELDS.issubset(actual):
            raise ValueError("driver report fields absent")
        actual_trace = base.trace_steps(actual["trace"])
    except (ValueError, TypeError, AssertionError, KeyError):
        return ["invalid_driver_report"], None
    status, data, heap = expected(commands, initial, failure, level)
    flags = []
    if actual["status"] != status or actual["results"] != data.hex():
        flags.append("external_result")
    if actual_trace != base.trace_steps(heap.trace):
        flags.append("ownership_trace")
    if not actual["input_matches"] or not actual["guards_match"] or actual["outstanding"]:
        flags.append("input_guard_or_unreleased_allocation")
    return flags, (actual["status"], actual["results"], actual_trace)


def compare(executable, level):
    failures = Counter()
    groups = Counter()
    first = {}
    count = matches = 0
    fingerprint = sha256()
    for name, commands, initial, failure in trials(level):
        count += 1
        flags, actual = compare_one(executable,name,commands,initial,failure,level)
        fingerprint.update(json.dumps(actual, separators=(",",":")).encode())
        if not flags:
            matches += 1
            continue
        groups[name] += 1
        for flag in flags:
            failures[flag] += 1
            if flag not in first:
                first[flag] = {"case":name,"fault_position":failure}
    return {"observations":count, "matched":matches,"differences_by_observation":dict(failures),
            "failed_scenario_groups":dict(groups),"first_discrepancy":first,
            "observable_fingerprint":fingerprint.hexdigest()}


def evaluate(raw, directory, language, level, compiler):
    directory.mkdir()
    source = directory / BASENAMES[language]
    source.write_bytes(raw)
    result = {"language":language,"level":level,"candidate_sha256":sha256(raw).hexdigest(),
              "baseline_sha256":sha256((BASE_PATH/"variants/02"/BASENAMES[language]).read_bytes()).hexdigest(),
              "phases":{}, "machine_stopped_at":None,"passed":False}

    def checked(name, command):
        state = build(command,directory,name)
        result["phases"][name] = state
        if state["state"] != "passed":
            if result["machine_stopped_at"] is None:
                result["machine_stopped_at"] = name
            return False
        return True

    if language == "pank":
        result["pank_cli_sha256"] = sha256(compiler.read_bytes()).hexdigest()
        if not checked("pank-check",[compiler,"--check",source]):
            return result
        compiled = directory/"emitted.c"
        if not checked("pank-c17-emit",[compiler,"--contracts=check","--emit-c-library",compiled.with_suffix(""),source]):
            return result
    else:
        compiled = source

    for phase, flags in (("strict",["-O2"]),("sanitizers",SANITIZERS)):
        binary = directory / phase
        if not checked(f"{phase}-c17-build",[*GCC,*flags,compiled,*LINK,"-o",binary]):
            return result
        outcome = compare(binary,level)
        result["phases"][f"{phase}-observations"] = outcome
        if outcome["matched"] != outcome["observations"] and result["machine_stopped_at"] is None:
            result["machine_stopped_at"] = f"{phase}-observations"
    if language == "c":
        analysis = build([*GCC,"-O0","-fanalyzer","-c",source,"-o",directory/"static.o"],
                         directory,"gcc-analyzer")
        result["phases"]["gcc-analyzer-observation"] = analysis
    result["passed"] = result["machine_stopped_at"] is None
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("level",type=int,choices=range(1,6))
    parser.add_argument("language",choices=BASENAMES)
    parser.add_argument("directory",type=Path)
    parser.add_argument("--compiler",type=Path)
    sources = parser.add_mutually_exclusive_group(required=True)
    sources.add_argument("--candidate",type=Path)
    sources.add_argument("--reference",action="store_true")
    args = parser.parse_args()
    compiler = args.compiler.resolve() if args.compiler else None
    if args.language=="pank" and compiler is None:
        parser.error("Pank uses the fixed --compiler")
    fixture_source = reference(args.language,args.level).encode() if args.reference else args.candidate.read_bytes()
    result = evaluate(fixture_source,args.directory.resolve(),args.language,args.level,compiler)
    (args.directory/"result.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({"level":args.level,"language":args.language,"passed":result["passed"],
                      "machine_stopped_at":result["machine_stopped_at"],
                      "counts":{label:(row["matched"],row["observations"]) for label,row in result["phases"].items()
                                if label.endswith("-observations")}}))
    return 0 if result["passed"] else 1


if __name__=="__main__":
    raise SystemExit(main())
