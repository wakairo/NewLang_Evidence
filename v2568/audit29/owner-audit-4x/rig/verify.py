"""Build fixed candidates and compare them to an independent oracle, offline."""
import argparse
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import time

from oracle import cases_with_oom, expected, trace_steps

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
GCC = ["gcc-14", "-std=c17", "-pedantic-errors", "-Wall", "-Wextra", "-Werror", "-fno-builtin"]
SAN = ["-O1", "-fsanitize=address,undefined", "-fno-sanitize-recover=all",
       "-fno-omit-frame-pointer", "-fno-pie", "-no-pie"]
WRAP = ["-Wl,--wrap=calloc,--wrap=free"]
RUN_ENV = dict(os.environ, ASAN_OPTIONS="detect_leaks=1:halt_on_error=1",
               UBSAN_OPTIONS="halt_on_error=1")
KINDS = {"baseline": (True, None), "01": (False, 1), "02": (False, None),
         "03": (False, 3), "04": (False, 4)}


def run(argv, env=None, timeout=90):
    start = time.monotonic()
    result = subprocess.run(argv, capture_output=True, text=True, env=env, timeout=timeout)
    return result, round((time.monotonic()-start)*1000, 3)


def must_build(argv, logfile):
    result, ms = run(argv, timeout=180)
    logfile.write_text(result.stdout+result.stderr)
    if result.returncode:
        raise RuntimeError(f"build failed: {logfile}")
    return ms


def source_path(root, language, code):
    kind = ["baseline"] if code == "baseline" else ["variants",code]
    path = Path(*kind) / ("index.c" if language == "c" else "index.nl")
    if (root / path).is_file():
        return root / path
    return root / language / path


def normalized(data):
    trace = trace_steps(data["trace"])
    return data["status"], data["results"], trace


def expectation(commands, initial, fail, legacy=False, defect=None):
    status, output, heap = expected(commands, initial, fail, defect, legacy)
    return status, output.hex(), trace_steps(heap.trace)


def check_binary(binary, mode):
    legacy, defect = KINDS[mode]
    findings = Counter()
    broken = []
    observed_data = []
    for name, commands, initial, fail in CASES:
        result, _ = run([binary,str(fail),commands.hex(),initial.hex()], RUN_ENV, 15)
        if result.returncode:
            broken.append({"case":name,"fault":fail,"kind":"driver_or_sanitizer","detail":result.stderr[:2500]})
            continue
        actual = json.loads(result.stdout)
        if not actual["input_matches"] or not actual["guards_match"] or actual["outstanding"]:
            broken.append({"case":name,"fault":fail,"kind":"unexpected_memory_effect","outstanding":actual["outstanding"]})
            continue
        try:
            received = normalized(actual)
        except AssertionError:
            broken.append({"case":name,"fault":fail,"kind":"unpaired_release"})
            continue
        required = expectation(commands, initial, fail, legacy, defect)
        if received != required:
            broken.append({"case":name,"fault":fail,"kind":"target_mismatch",
                           "actual":received,"expected":required})
        baseline = expectation(commands, initial, fail)
        if received != baseline:
            section = tuple(key for key, a, b in zip(("outer","output","identity"),baseline,received) if a != b)
            findings["+".join(section)] += 1
        observed_data.append(received)
    return {"observations":len(CASES),"expected_match":len(CASES)-len(broken),
            "differences_from_new_contract":dict(findings),"first_unexpected":broken[:8],
            "observable_fingerprint":sha256(json.dumps(observed_data, sort_keys=True,
                                          separators=(",",":")).encode()).hexdigest()}


def audit(root, compiler, output, language, code, single=None):
    source = single or source_path(root, language, code)
    directory = output / f"{language}-{code}"
    directory.mkdir()
    timings = {}
    if language == "pank":
        timings["check_ms"] = must_build([compiler,"--check",source],directory/"check.log")
        timings["emit_ms"] = must_build([compiler,"--contracts=check","--emit-c-library",directory/"emitted",source],
                                         directory/"emit.log")
        compiled_input = directory/"emitted.c"
    else:
        compiled_input = source
    static = {}
    if language == "c":
        try:
            proc, ms = run([*GCC,"-O0","-fanalyzer","-c",compiled_input,"-o",directory/"static.o"],timeout=60)
            (directory/"static.log").write_text(proc.stdout+proc.stderr)
            static = {"exit":proc.returncode,"warnings":len(re.findall(r"warning:",proc.stderr)), "ms":ms}
        except subprocess.TimeoutExpired:
            static = {"state":"time_limit"}
    run_data = {"source_sha256":sha256(source.read_bytes()).hexdigest(),"timings":timings,"static":static}
    for name, flags in (("strict",["-O2"]),("sanitizers",SAN)):
        executable = directory/name
        timings[f"{name}_build_ms"]=must_build([*GCC,*flags,compiled_input,HERE/"driver.c",*WRAP,"-o",executable],
                                              directory/f"build-{name}.log")
        tick=time.monotonic()
        run_data[name]=check_binary(executable,code)
        timings[f"{name}_run_ms"]=round((time.monotonic()-tick)*1000,3)
        row=run_data[name]
        print(language,code,name,f"{row['expected_match']}/{row['observations']}",
              row["differences_from_new_contract"],flush=True)
    return run_data


CASES = list(cases_with_oom())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler",type=lambda text: Path(text).resolve())
    parser.add_argument("output",type=lambda text: Path(text).resolve())
    parser.add_argument("--root",type=lambda text: Path(text).resolve(),default=ROOT)
    parser.add_argument("--language",choices=("c","pank"),action="append")
    parser.add_argument("--candidate",choices=tuple(KINDS),action="append")
    parser.add_argument("--single",type=lambda text: Path(text).resolve())
    args = parser.parse_args()
    arms, codes = args.language or ("c","pank"), args.candidate or tuple(KINDS)
    if args.single and (len(arms)!=1 or len(codes)!=1):
        parser.error("--single requires exactly one language and candidate")
    args.output.mkdir()
    results={}
    for code in codes:
        for arm in arms:
            results[f"{arm}-{code}"]=audit(args.root,args.compiler,args.output,arm,code,args.single)
            (args.output/"observations.json").write_text(json.dumps(results,indent=2)+"\n")
    failed=False
    for code in codes:
        for config in ("strict","sanitizers"):
            rows=[results[f"{arm}-{code}"][config] for arm in arms]
            if len({row["observable_fingerprint"] for row in rows})!=1:
                print(code,config,"cross-language trial differs",flush=True)
                failed=True
            failed |= any(row["expected_match"]!=row["observations"] for row in rows)
            if code=="02":
                failed |= any(row["differences_from_new_contract"] for row in rows)
            else:
                failed |= any(not row["differences_from_new_contract"] for row in rows)
    return failed


if __name__=="__main__":
    raise SystemExit(main())
