"""Keyless compile/run and observable partial scores for the new ledger."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess

from ledger_cases import expectations, suite

HERE=Path(__file__).resolve().parent
ENV={"PATH":"/usr/bin:/bin","LC_ALL":"C","ASAN_OPTIONS":"detect_leaks=1:halt_on_error=1",
     "UBSAN_OPTIONS":"halt_on_error=1:print_stacktrace=1"}


def execute(args,timeout,text=None):
    try:
        return subprocess.run(args,input=text,capture_output=True,text=True,errors="replace",
                              timeout=timeout,env=ENV,check=False)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args,124,"","time limit exceeded")


def get_cases(stage, sealed=None):
    if sealed is None:
        rows=suite(176104)
    else:
        raw=sealed.read_bytes()
        if sha256(raw).hexdigest()!=(HERE/"HOLDOUT.sha256").read_text().strip():
            raise ValueError("Holdout does not match its fixed SHA-256 commitment")
        if stage!=3:
            raise ValueError("Holdout scoring is only defined for the final contract")
        rows=json.loads(raw)
    return [row for row in rows if row["stage"]<=stage]


def observe(binary, cases, stage, detailed):
    groups=defaultdict(lambda:{"passed":0,"cases":0,"observations":0,"matched":0})
    witness={}
    for row in cases:
        events=row["events"]
        expected=expectations(row,stage)
        ran=execute([binary],20,"".join(f"{mode} {frame}\n" for mode,frame in events))
        actual=ran.stdout.splitlines()
        group=groups[row["group"]]
        group["cases"]+=1
        group["observations"]+=len(expected)
        error=next((i for i,value in enumerate(expected)
                    if i>=len(actual) or actual[i]!=value),None)
        matched=len(expected) if error is None else error
        good=error is None and not ran.returncode and len(actual)==len(expected)
        group["passed"]+=good
        group["matched"]+=matched if good or error is not None else max(0,matched-1)
        if detailed and not good and row["group"] not in witness:
            index=error if error is not None else len(expected)-1
            witness[row["group"]]={
                "group":row["group"],"prefix":events[:index+1],
                "expected":expected[index],"actual":actual[index] if index<len(actual) else None,
                "diagnostic":ran.stderr[:1000],
            }
    return dict(groups),list(witness.values())


def score(arm,source,output,stage,compiler=None,sealed=None):
    cases=get_cases(stage,sealed)
    output.mkdir()
    source_bytes=source.read_bytes()
    unit=output/("ledger.c" if arm=="c" else "ledger.nl")
    unit.write_bytes(source_bytes)
    result={"arm":arm,"candidate_sha256":sha256(source_bytes).hexdigest(),"stage":stage,
            "partition":"sealed" if sealed else "public","groups":{},"test_groups":0}

    def finish():
        (output/"result.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
        return result

    if sealed is not None:
        result["holdout_sha256"]=(HERE/"HOLDOUT.sha256").read_text().strip()

    def build(name, args):
        completed=execute(args,120)
        (output/f"{name}.log").write_text(completed.stdout+completed.stderr)
        if completed.returncode:
            if sealed is None:
                result["diagnostic"]=completed.stderr[:4500]
            result["stopped_at"]=name
            return False
        return True

    if arm=="pank":
        result["compiler_sha256"]=sha256(compiler.read_bytes()).hexdigest()
        if not build("pank-check",[compiler,"--check",unit]):
            return finish()
        if not build("pank-export",[compiler,"--contracts=check","--emit-c-library",output/"emitted",unit]):
            return finish()
        unit=output/"emitted.c"
    failures=[]
    common=["gcc-14","-std=c17","-Wall","-Wextra","-Werror"]
    if arm=="pank":
        common.extend(("-Wno-unused-function","-Wno-unused-variable","-Wno-unused-parameter",
                       "-Wno-unused-but-set-variable"))
    for mode,flags in (("strict",("-O2",)),("sanitizers",("-O1","-g","-fsanitize=address,undefined",
                                                     "-fno-omit-frame-pointer","-no-pie"))):
        binary=output/mode
        if not build(f"{mode}-build",[*common,*flags,HERE/"driver.c",unit,"-o",binary]):
            return finish()
        result["groups"][mode],counterexamples=observe(binary,cases,stage,sealed is None)
        failures.extend(counterexamples)
    first,second=result["groups"]["strict"],result["groups"]["sanitizers"]
    result["verified_by_test"]=[g for g in sorted(first)
                                if all(rows[g]["passed"]==rows[g]["cases"] for rows in (first,second))]
    result["test_groups"]=len(result["verified_by_test"])
    result["total_groups"]=len(first)
    if sealed is None:
        unique={failure["group"]:failure for failure in reversed(failures)}
        result["counterexamples"]=list(unique.values())[-3:]
    return finish()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm",choices=("c","pank"))
    parser.add_argument("candidate",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--stage",type=int,choices=(1,2,3),required=True)
    parser.add_argument("--compiler",type=Path)
    parser.add_argument("--sealed",type=Path)
    args=parser.parse_args()
    if args.arm=="pank" and args.compiler is None:
        parser.error("Pank requires the fixed compiler path")
    if os.environ.get("PANK_PILOT_OPENAI_KEY"):
        parser.error("Unset the owner key before grading")
    result=score(args.arm,args.candidate.resolve(),args.output.resolve(),args.stage,
                 args.compiler.resolve() if args.compiler else None,args.sealed)
    print(json.dumps({k:result[k] for k in ("test_groups","total_groups","stopped_at","candidate_sha256")
                      if k in result}))


if __name__=="__main__":
    main()
