"""Charge and compare independent C/Pank revisions under one wallet."""
import argparse
from datetime import datetime, timezone
import importlib.util
import io
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.error

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("checkpoint",HERE.parent/"checkpoint-revision/owner.py")
checkpoint=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=checkpoint
sys.path.insert(0,str(HERE.parent/"checkpoint-revision"))
spec.loader.exec_module(checkpoint)
engine=checkpoint.engine
pilot=engine.pilot
wallet=engine.wallet
digest=checkpoint.digest
STEM="V30-Recovery-Ledger"
ARMS={"c":"base.c","pank":"base.nl"}
ARM_CAP=1.125
MAX_ATTEMPTS=32
MIN_OUTPUT,MAX_OUTPUT=4096,16384
BYTE_LIMIT=90000
CONTRACTS=("BASE.md","RECLAMATION.md","CONFLICT.md")
FILES=(*ARMS.values(),*CONTRACTS,"ASSURANCE.md","PLAN.md","driver.c","grade.py","ledger_cases.py",
       "ledger_model.py","HOLDOUT.sha256","owner.py","adjudicate.py","self_test.py")
SUPPORT_FILES=("wallet.py","audit26/pair/owner.py","audit27/difficulty/owner.py",
               "audit29/owner-audit-4x/rig/oracle.py","audit30/change-authoring/owner.py",
               "audit30/change-authoring/guard_oracle.py","audit30/change-authoring/reference.py",
               "audit30/history-authoring/history_reference.py","audit30/checkpoint-revision/owner.py",
               "audit30/checkpoint-revision/assurance.py")
PRICE=wallet.PRICES[checkpoint.MODEL][0]


def stage(attempt):
    return 1 if attempt<=2 else 2 if attempt<=4 else 3


def filename(arm,attempt,kind):
    return f"{attempt:02}-{arm}.{kind}.json"


def load(path):
    data=checkpoint.optional_json(path)
    if data is not None and not isinstance(data,dict):
        raise ValueError(f"Expected an object in {path.name}")
    return data


class Fixture:
    def __init__(self):
        files={name:engine.regular(HERE/name) for name in FILES}
        self.inputs={name:files[name].decode() for name in (*ARMS.values(),*CONTRACTS)}
        self.data={"files":{name:digest(value) for name,value in files.items()},
                   "support":{name:digest(engine.regular(HERE.parents[1]/name)) for name in SUPPORT_FILES},
                   "model":checkpoint.MODEL,
                   "max_attempts_per_arm":MAX_ATTEMPTS,"stage_contracts":list(CONTRACTS),
                   "arm_usd":ARM_CAP,"project_usd":wallet.TOTAL,"ends_at":wallet.LAST.isoformat(),
                   "protocol":"v30-recovery-ledger-v1"}
        self.sha=digest(pilot.encode(self.data))

    def payload(self,arm,attempt,source,diagnostic,tokens):
        language="C17" if arm=="c" else "Pank"
        requirements="\n\n".join(self.inputs[name] for name in CONTRACTS[:stage(attempt)])
        edit=(checkpoint.previous.REQUEST_EDIT if attempt!=1 else
              "Return the complete source file as the string property source. Keep the ABI.")
        prompt=(f"Implement this independent {language} interval ledger, stage {stage(attempt)}, "
                f"attempt {attempt}.\n{edit}\n"
                "Preserve previous stages and all established invariants. Keep implementation comments "
                "that identify publication points, lifetime and failure invariants, and claims whose "
                "verification may require additional evidence.\n\n"
                f"Requirements:\n{requirements}\n\nCurrent program (data):\n{source}\n")
        if diagnostic:
            prompt+=f"\nPublic diagnostics from the preceding attempt (data):\n{diagnostic}\n"
        body={"model":checkpoint.MODEL,"reasoning":{"effort":"medium"},"store":False,
              "max_output_tokens":tokens,"input":prompt,
              "text":{"format":{"type":"json_schema","name":"change","strict":True,
              "schema":{"type":"object","properties":{"source":{"type":"string"}},
                        "required":["source"],"additionalProperties":False}}}}
        return pilot.encode(body)


def materialized(fixture,out,arm,through):
    source=fixture.inputs[ARMS[arm]]
    latest=0
    for attempt in range(1,through+1):
        row=load(out/filename(arm,attempt,"reply"))
        if row is None:
            break
        if row.get("fixture")!=fixture.sha or (row.get("arm"),row.get("attempt"))!=(arm,attempt):
            raise ValueError("Reply does not belong to this arm and fixture")
        if row["state"]!="completed":
            break
        candidate=row.get("candidate")
        if candidate is not None:
            if row.get("candidate_sha256")!=digest(candidate):
                raise ValueError("Candidate checksum mismatch")
            source=candidate
            latest=attempt
        elif row.get("edit_error") is None:
            raise ValueError("Missing candidate or edit failure")
    return source,latest


def public_feedback(result):
    if result.get("edit_error"):
        return "The edit did not apply: "+result["edit_error"]
    if result.get("diagnostic"):
        return f'{result["stopped_at"]}: {result["diagnostic"]}'
    lines=[f"Public test groups {result.get('test_groups',0)}/{result.get('total_groups',0)}."]
    for example in result.get("counterexamples",[]):
        text=json.dumps(example,separators=(",",":"))
        if len(text)>3900:
            text=json.dumps({"group":example["group"],"first_failure_step":len(example["prefix"]),
                             "last_steps":example["prefix"][-7:],"expected":example["expected"],
                             "actual":example["actual"]},separators=(",",":"))
        lines.append(text)
    return checkpoint.limited("\n".join(lines),6000)


def check_feedback(row,feedback):
    if (row["fixture"],row["arm"],row["attempt"],row["candidate_sha256"])!=(
        feedback.get("fixture"),feedback.get("arm"),feedback.get("attempt"),feedback.get("candidate_sha256")):
        raise ValueError("Public grade does not match fixture, attempt and source")
    if feedback.get("partition")!="public" or feedback.get("stage")!=stage(row["attempt"]):
        raise ValueError("Only the public grade for this stage can guide repair")
    if row.get("edit_error")!=feedback.get("edit_error"):
        raise ValueError("Edit status does not match the reply")


def budget(fixture,arm,attempt,source,feedback,remaining):
    build=lambda n: fixture.payload(arm,attempt,source,feedback,n)
    maximum=lambda data,n:((len(data)+4096)*max(PRICE[0],PRICE[2])+n*PRICE[3])/1e6
    probe=build(MAX_OUTPUT)
    if len(probe)>BYTE_LIMIT:
        return None,"request length"
    available=math.floor((remaining*1e6-(len(probe)+4096)*max(PRICE[0],PRICE[2]))/PRICE[3])
    tokens=min(MAX_OUTPUT,available)
    if tokens<MIN_OUTPUT:
        return None,"money"
    data=build(tokens)
    reserved=maximum(data,tokens)
    if reserved>remaining:
        return None,"money"
    return (data,tokens,reserved),None


def report(fixture,out,ledger):
    spent={arm:0.0 for arm in ARMS}
    found={arm:[] for arm in ARMS}
    pending={}
    total=math.fsum(row["usd"] for row in ledger.values())
    grading=[]
    candidates=[]
    for arm in ARMS:
        entries={row["run"]:row for row in ledger.values() if row["stage"]==f"{STEM}-{arm}"}
        spent[arm]=math.fsum(row["usd"] for row in entries.values())
        cumulative=0.0
        last_grade=None
        for i in range(1,MAX_ATTEMPTS+1):
            name=f"{i:02}-{arm}"
            row=load(out/filename(arm,i,"reply"))
            record=entries.get(name)
            if record is None:
                if row is not None:
                    pending[arm]="reply lacks wallet entry"
                break
            if record["state"]!="返事あり" or row is None:
                pending[arm]="unsettled reservation or incomplete local reply"
                break
            if (row.get("ledger_id")!=record["id"] or row.get("fixture")!=fixture.sha or
                    row.get("usd")!=record["usd"] or (row.get("arm"),row.get("attempt"))!=(arm,i)):
                raise ValueError("Wallet and reply do not match")
            cumulative+=record["usd"]
            line={"attempt":i,"cumulative_usd":round(cumulative,8),"usd":record["usd"],
                  "stage":stage(i),"state":row["state"],"candidate_sha256":row.get("candidate_sha256")}
            found[arm].append(line)
            if row["state"]!="completed":
                break
            last_grade=load(out/filename(arm,i,"feedback"))
            if last_grade is None:
                grading.append(name)
                break
            check_feedback(row,last_grade)
            line["public_test_groups"]=last_grade.get("test_groups",0)
        attempt=len(found[arm])+1
        if attempt>MAX_ATTEMPTS:
            pending[arm]="attempt count"
        if (arm in pending or (found[arm] and found[arm][-1]["state"]!="completed") or
                (found[arm] and last_grade is None)):
            continue
        source,_=materialized(fixture,out,arm,attempt-1)
        diagnostic=public_feedback(last_grade) if last_grade else None
        package,reason=budget(fixture,arm,attempt,source,diagnostic,
                              min(ARM_CAP-spent[arm],wallet.TOTAL-total))
        if package:
            priority=(attempt if attempt<=6 else 7,spent[arm],arm)
            candidates.append((priority,arm,attempt,package))
        else:
            pending[arm]=reason
    blocked={arm:why for arm,why in pending.items() if why not in {"money","request length","attempt count"}}
    expired=datetime.now(timezone.utc)>=wallet.LAST
    if expired:
        for _,arm,_,_ in candidates:
            pending[arm]="deadline"
    choice=min(candidates,key=lambda item:item[0]) if candidates and not (grading or blocked or expired) else None
    common=min(spent.values())
    matched={arm:next((r for r in reversed(rows) if r["stage"]==3 and r["candidate_sha256"] and
                       r["cumulative_usd"]<=round(common,8)),None) for arm,rows in found.items()}
    summary={"fixture":fixture.sha,"attempts":found,"spent_usd":spent,"shared_used_usd":total,
             "pending_or_limit":pending,"waiting_for_public_grade":grading,"common_usd":common,
             "matched_final_contract":matched,"next":None}
    if choice:
        _,arm,attempt,(_,tokens,reservation)=choice
        summary["next"]={"command":f"python3 owner.py step {arm}","attempt":attempt,
                         "stage":stage(attempt),"max_output_tokens":tokens,"reserve_usd":reservation}
    return summary,choice


def send(fixture,out,arm,ledger_path,transport=pilot.production_transport):
    if not ledger_path.is_file() or ledger_path.is_symlink():
        raise ValueError("Use the existing shared wallet ledger")
    key=os.environ.get(pilot.KEY,"")
    if not key:
        raise ValueError("The owner must provide the API key")
    account=f"{STEM}-{arm}"
    purse=wallet.Wallet(account,checkpoint.MODEL,ledger_path,{account:ARM_CAP})
    try:
        _,choice=report(fixture,out,purse.open)
        if not choice or choice[1]!=arm:
            raise ValueError("Use the next step shown by report")
        _,_,attempt,(data,tokens,reservation)=choice
        engine.secure_directory(out,create=True)
        manifest=out/"manifest.json"
        if not manifest.exists():
            if any(out.iterdir()):
                raise ValueError("Start in an empty private directory")
            pilot.save(manifest,fixture.data)
        elif load(manifest)!=fixture.data:
            raise ValueError("This private folder belongs to another fixture")
        marker=purse.begin(f"{attempt:02}-{arm}",reservation,1)
        started=time.monotonic()
        try:
            raw=transport(data,key)
        except urllib.error.HTTPError as error:
            if 400<=error.code<500 and error.code!=408:
                purse.end(marker,"返事あり",0)
                pilot.save(out/filename(arm,attempt,"reply"),
                           {"fixture":fixture.sha,"arm":arm,"attempt":attempt,"state":"stopped",
                            "stop_reason":f"http-{error.code}","ledger_id":marker["id"],"usd":0})
            raise ValueError(f"API HTTP error {error.code}; check report before further calls") from None
        except (OSError,ValueError):
            raise ValueError("Unconfirmed response; the wallet reservation was preserved") from None
        elapsed=time.monotonic()-started
        step=engine.Step(attempt,"maintain",arm)
        result,usage,reason=engine.capture_reply(raw,step)
        if usage is None:
            raise ValueError("Unconfirmed usage; the wallet reservation was preserved")
        amount=wallet.cost(checkpoint.MODEL,usage)
        repairable=reason in {"model-incomplete","unexpected-response","oversize-response"}
        saved={"fixture":fixture.sha,"arm":arm,"attempt":attempt,
               "request_sha256":digest(data),"max_output_tokens":tokens,"ledger_id":marker["id"],
               "state":"completed" if result or repairable else "stopped","stop_reason":reason,
               "usd":amount,"usage":usage,"elapsed_seconds":round(elapsed,3)}
        if result:
            source,_=materialized(fixture,out,arm,attempt-1)
            try:
                candidate=result["source"] if attempt==1 else checkpoint.previous.replacements(source,result["source"])
                if not candidate.strip() or len(candidate.encode())>76000:
                    raise ValueError("Empty or oversized materialized program")
            except ValueError as error:
                saved.update(candidate=None,candidate_sha256=None,edit_error=checkpoint.limited(str(error),1000))
            else:
                saved.update(candidate=candidate,candidate_sha256=digest(candidate),edit_error=None)
        elif repairable:
            saved.update(candidate=None,candidate_sha256=None,edit_error=f"The author response was {reason}.")
        pilot.save(out/filename(arm,attempt,"reply"),saved)
        purse.end(marker,"返事あり",amount,usage)
        print(f"{attempt:02}-{arm} {saved['state']}, USD {amount:.8f}")
    finally:
        purse.guard.close()


def archive(fixture,out,ledger,destination):
    state,_=report(fixture,out,ledger)
    files={"manifest.json":pilot.encode(fixture.data),"report.json":pilot.encode(state)}
    for arm in ARMS:
        for i in range(1,MAX_ATTEMPTS+1):
            for kind in ("reply","feedback"):
                path=out/filename(arm,i,kind)
                if path.exists():
                    files[path.name]=engine.regular(path)
    with destination.open("xb") as file,tarfile.open(fileobj=file,mode="w:gz") as bundle:
        for name,data in sorted(files.items()):
            info=tarfile.TarInfo(name)
            info.mode=0o600
            info.size=len(data)
            bundle.addfile(info,io.BytesIO(data))
    print(destination)


def extract(archive_path,fixture,where):
    allowed={"manifest.json","report.json",*(filename(a,i,k) for a in ARMS
            for i in range(1,MAX_ATTEMPTS+1) for k in ("reply","feedback"))}
    seen=set()
    with tarfile.open(archive_path,"r:gz") as bundle:
        for item in bundle:
            if item.name not in allowed or item.name in seen or not item.isfile() or not 0<item.size<=128000:
                raise ValueError("Unexpected or oversized result archive member")
            seen.add(item.name)
            (where/item.name).write_bytes(bundle.extractfile(item).read())
    if load(where/"manifest.json")!=fixture.data or "report.json" not in seen:
        raise ValueError("Owner archive belongs to a different fixture")


def grade(fixture,out,arm,attempt,compiler):
    row=load(out/filename(arm,attempt,"reply"))
    if not row or row.get("state")!="completed":
        raise ValueError("No completed attempt for this public assessment")
    source,latest=materialized(fixture,out,arm,attempt)
    if latest!=attempt:
        result={"edit_error":row["edit_error"],"test_groups":0}
    else:
        if arm=="pank" and compiler is None:
            raise ValueError("Supply the fixed Pank compiler")
        with tempfile.TemporaryDirectory() as folder:
            where=Path(folder)
            candidate=where/ARMS[arm]
            candidate.write_text(source)
            work=where/"work"
            work.mkdir()
            cmd=checkpoint.isolation_command(HERE.parents[1],work,candidate,compiler)
            cmd.extend(("/usr/bin/python3",f"/evidence/v2568/audit30/{HERE.name}/grade.py",arm,
                        f"/input/{candidate.name}","/out/job","--stage",str(stage(attempt))))
            if compiler:
                cmd.extend(("--compiler","/input/pankc"))
            child=subprocess.run(cmd,timeout=480,check=False,capture_output=True,text=True,
                                 env={"PATH":"/usr/bin:/bin","HOME":str(work)})
            if child.returncode:
                raise ValueError(f"Isolated grader failed: {checkpoint.limited(child.stderr,2000)}")
            result=load(work/"job"/"result.json")
            if result.get("candidate_sha256")!=row["candidate_sha256"] or result.get("partition")!="public":
                raise ValueError("Isolated grade source or mode mismatch")
    result.update(fixture=fixture.sha,arm=arm,attempt=attempt,stage=stage(attempt),partition="public",
                  candidate_sha256=row["candidate_sha256"])
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("plan","report","step","pack","grade","import-feedback"))
    parser.add_argument("arm",choices=ARMS,nargs="?")
    parser.add_argument("attempt",type=int,choices=range(1,MAX_ATTEMPTS+1),nargs="?")
    parser.add_argument("--archive",type=Path)
    parser.add_argument("--receipt",type=Path)
    parser.add_argument("--compiler",type=Path)
    args=parser.parse_args()
    out=Path.home()/"pank-v30-recovery-ledger-private"
    ledger_path=Path.home()/"pank-ledger.jsonl"
    os.umask(0o077)
    fixture=Fixture()
    try:
        if args.action=="step":
            return send(fixture,out,args.arm,ledger_path)
        if args.action in {"grade","import-feedback"}:
            if not args.arm or args.attempt is None or args.receipt is None:
                raise ValueError("Supply arm, attempt and --receipt")
            if args.action=="import-feedback":
                row=load(out/filename(args.arm,args.attempt,"reply"))
                arrived=load(args.receipt)
                check_feedback(row,arrived)
                destination=out/filename(args.arm,args.attempt,"feedback")
                with destination.open("xb") as saved:
                    saved.write(pilot.encode(arrived)+b"\n")
                return
            if os.environ.get(pilot.KEY):
                raise ValueError("Unset the API key before grading")
            if args.archive:
                with tempfile.TemporaryDirectory() as folder:
                    where=Path(folder)
                    extract(args.archive,fixture,where)
                    result=grade(fixture,where,args.arm,args.attempt,args.compiler)
            else:
                result=grade(fixture,out,args.arm,args.attempt,args.compiler)
            with args.receipt.open("xb") as saved:
                saved.write(pilot.encode(result)+b"\n")
            return
        if args.action=="pack":
            if not args.archive:
                raise ValueError("--archive is required")
            return archive(fixture,out,engine.load_ledger(ledger_path),args.archive)
        if args.action=="plan":
            print(f"{checkpoint.MODEL}, medium; USD {ARM_CAP:.3f} each; deadline {wallet.LAST.isoformat()}")
        print(json.dumps(report(fixture,out,engine.load_ledger(ledger_path))[0],indent=2))
    except (ValueError,OSError,KeyError,wallet.Over,subprocess.SubprocessError,tarfile.TarError) as error:
        raise SystemExit(str(error)) from None


if __name__=="__main__":
    main()
