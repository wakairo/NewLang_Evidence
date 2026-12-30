"""Run the frozen index-state oracle on separately sandboxed owner candidates."""
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

FIXED = Path("/fixed")
CANDIDATES = Path("/candidates")
OUT = Path("/out")
CLI = Path("/compiler/newlangc")
CLI_SHA256 = "ab32d594624df938718b47aa0c70e0b37a13c70dbfb52cb3ecaad369a725879e"
sys.path.insert(0, str(FIXED))
from oracle import assert_trace, cases, expected, fault_positions

COMMON = ["/usr/bin/gcc-14", "-std=c17", "-pedantic-errors", "-Wall", "-Wextra", "-Werror",
          "-fno-builtin", "-I", FIXED, "-fno-use-linker-plugin"]
WRAP = ["-Wl,--wrap=calloc,--wrap=free"]
SAN = ["-O1", "-g", "-fsanitize=address,undefined", "-fno-sanitize-recover=all",
       "-fno-omit-frame-pointer", "-fno-pie", "-no-pie"]
ENV = dict(os.environ, ASAN_OPTIONS="detect_leaks=1:halt_on_error=1", UBSAN_OPTIONS="halt_on_error=1")


def invoke(cmd, folder, label):
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, env=ENV, cwd=folder, timeout=75)
    except subprocess.TimeoutExpired:
        return {"state":"timeout"}
    (folder/f"{label}.log").write_text(proc.stdout+proc.stderr)
    raw=proc.stderr
    ids=(re.findall(r"\[([A-Z][A-Z0-9-]+)\]",raw) if label.startswith("pank-")
         else re.findall(r"\[-W(?:error=)?([\w-]+)\]",raw))
    return {"state":"pass" if proc.returncode == 0 else "failed", "exit":proc.returncode,
            "diagnostics": sorted(set(ids)),
            "warning_count":len(re.findall(r"(?m)^[^\n]*warning:",raw)),
            "error_count":len(re.findall(r"(?m)^[^\n]*error",raw))}


def trial(exe, phase, case, failure):
    wanted=expected(phase,case,failure)
    try:
        proc=subprocess.run([exe,str(failure),case.commands.hex(),case.initial_output.hex()],
                            capture_output=True,text=True,timeout=8,env=ENV)
    except subprocess.TimeoutExpired:
        return ["timeout"],None,None
    if proc.returncode:
        if "AddressSanitizer" in proc.stderr:
            kind="ASan"
        elif "runtime error:" in proc.stderr:
            kind="UBSan"
        else:
            kind="driver terminated"
        return [kind],None,proc
    issues=[]
    try:
        seen=json.loads(proc.stdout)
        pairs=(("status",wanted.status,"status"),
               ("results",wanted.results.hex(),"command results"),
               ("input_matches",True,"input changed"),
               ("guards_match",True,"bound guard changed"),
               ("outstanding",0,"live allocations"))
        issues=[name for key,value,name in pairs if seen[key]!=value]
        try:
            assert_trace(wanted.trace,seen["trace"])
        except (AssertionError,KeyError,TypeError):
            issues.append("allocation trace")
        # Record the first mismatching public command ordinal, never response bytes.
        first_command=None
        if "command results" in issues:
            got=bytes.fromhex(seen["results"])
            for at,(x,y) in enumerate(zip(got,wanted.results)):
                if x!=y:
                    first_command=at//4+1 if at<len(case.commands) else "output tail"
                    break
        return issues,first_command,proc
    except (ValueError, KeyError, TypeError):
        return ["invalid driver record"],None,proc


def oracle_run(exe, phase, folder, label):
    counts=Counter()
    total=passed=0
    first={}
    timeouts=0
    target=sum(len(fault_positions(phase,c)) for c in cases(phase))
    for case in cases(phase):
        for fault in fault_positions(phase,case):
            total+=1
            issues,command,raw=trial(exe,phase,case,fault)
            if not issues:
                passed+=1
            else:
                counts.update(issues)
                if case.name not in first:
                    first[case.name]={"sequence":case.name,"fail_at":fault,"failure_kinds":issues,
                                      "first_output_difference_command":command}
                    if raw is not None:
                        (folder/f"{label}-{case.name}.log").write_text(raw.stdout+raw.stderr)
                timeouts+= "timeout" in issues
                if timeouts>=3:
                    return {"expected_trials":target,"tested":total,"passed":passed,
                            "failure_counts":dict(counts),"first_failures":list(first.values())}
    return {"expected_trials":target,"tested":total,"passed":passed,
            "failure_counts":dict(counts),"first_failures":list(first.values())}


def one(task, arm, baseline=False):
    phase="before" if baseline else (("after_a" if task==1 else "after_b"))
    label=f"{task}-{arm}-{phase}"
    folder=OUT/label
    folder.mkdir()
    ext="c" if arm=="c" else "nl"
    source=(FIXED/f"base.{ext}" if baseline else CANDIDATES/f"task-{task}.{ext}")
    if not source.is_file():
        return {"phase":phase,"state":"candidate absent"}
    unit=source
    includes=[]
    result={"phase":phase}
    if arm=="pank":
        result["pank_check"]=invoke([CLI,"--check",source],folder,"pank-check")
        result["pank_c17"]=invoke([CLI,"--contracts=check","--emit-c-library",folder/"port",source],folder,"pank-c17")
        if result["pank_c17"]["state"]!="pass":
            return result
        unit=folder/"port.c"
        includes=["-include",folder/"port.h"]
        result["generated_assert_failure_sites"]=unit.read_text().count("NewLang: assertion failed")
    result["gcc_analyzer"]=invoke([*COMMON,"-Wno-error","-fanalyzer","-O0",*includes,unit,
                                    "-c","-o",folder/"analyzed.o"],folder,"gcc-analyzer")
    for cfg,flags in (("strict",["-O2"]),("sanitizers",SAN)):
        exe=folder/f"driver-{cfg}"
        build=invoke([*COMMON,*flags,*includes,unit,FIXED/"check_driver.c",*WRAP,"-o",exe],folder,f"build-{cfg}")
        result[f"{cfg}_build"]=build
        if build["state"]=="pass":
            result[cfg]=oracle_run(exe,phase,folder,cfg)
    return result


def main():
    assert hashlib.sha256(CLI.read_bytes()).hexdigest()==CLI_SHA256
    matrix = {phase: {case.name: len(fault_positions(phase, case)) for case in cases(phase)}
              for phase in ("before", "after_a", "after_b")}
    suite={"compiler_sha256":CLI_SHA256,"rows":{},"case_counts":matrix}
    variants=[(1,"c",False),(1,"pank",False),(2,"c",False),(2,"pank",False),
              (0,"c",True),(0,"pank",True)]
    for task,arm,baseline in variants:
        row=one(task,arm,baseline)
        suite["rows"][f"{task}-{arm}"]=row
        (OUT/"aggregate.json").write_text(json.dumps(suite,indent=2)+"\n")
        counts=[(mode, row[mode]["passed"],row[mode]["tested"]) for mode in ("strict","sanitizers") if mode in row]
        compile_states=[(mode,row[mode]["state"]) for mode in ("pank_check","pank_c17","strict_build","sanitizers_build") if mode in row]
        print(task,arm,counts,compile_states,flush=True)


if __name__=="__main__":
    main()
