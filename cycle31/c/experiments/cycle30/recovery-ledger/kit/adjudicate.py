"""Freeze the comparable pair and aggregate independent evidence."""
import argparse
import json
from pathlib import Path
import tempfile
import owner
from ledger_cases import GROUPS

PROPERTY_NAMES={name for names in GROUPS.values() for name in names}


def select(archive,output):
    fixture=owner.Fixture()
    with tempfile.TemporaryDirectory() as directory:
        root=Path(directory)
        owner.extract(archive,fixture,root)
        report=owner.load(root/"report.json")
        if (report.get("next") or report.get("waiting_for_public_grade") or
                any("unsettled" in why for why in report["pending_or_limit"].values())):
            raise ValueError("Complete the author schedule and settle usage before opening the sealed set")
        if report.get("fixture")!=fixture.sha:
            raise ValueError("Report fixture mismatch")
        cost={arm:round(sum(row["usd"] for row in report["attempts"][arm]),8) for arm in owner.ARMS}
        if any(abs(cost[a]-report["spent_usd"][a])>1e-8 for a in owner.ARMS):
            raise ValueError("Settled attempt costs do not match the archive totals")
        common=min(cost.values())
        output.mkdir(mode=0o700)
        selection={}
        for arm,filename in owner.ARMS.items():
            rows=report["attempts"][arm]
            total=0.0
            matches=[]
            for i,record in enumerate(rows,1):
                reply=owner.load(root/owner.filename(arm,i,"reply"))
                total+=reply["usd"]
                if (record["attempt"],record["stage"],record["usd"],record["candidate_sha256"])!=(
                    i,owner.stage(i),reply["usd"],reply.get("candidate_sha256")):
                    raise ValueError("Attempt information does not match its archived response")
                if record["stage"]==3 and record["candidate_sha256"] and round(total,8)<=common:
                    matches.append((record,round(total,8)))
            if not matches:
                selection[arm]=None
                continue
            chosen,charge=matches[-1]
            candidate,latest=owner.materialized(fixture,root,arm,chosen["attempt"])
            if latest!=chosen["attempt"] or owner.digest(candidate)!=chosen["candidate_sha256"]:
                raise ValueError("Matched-budget candidate is inconsistent")
            (output/filename).write_text(candidate)
            selection[arm]={"attempt":latest,"usd":charge,"candidate_sha256":owner.digest(candidate)}
        pair={"fixture":fixture.sha,"primary_budget_usd":common,"total_by_arm_usd":cost,
              "holdout_sha256":(owner.HERE/"HOLDOUT.sha256").read_text().strip(),"selection":selection}
        owner.pilot.save(output/"pair.json",pair)
        print(json.dumps(pair,indent=2))


def score(directory):
    pair=owner.load(directory/"pair.json")
    fixture=owner.Fixture()
    if pair["fixture"]!=fixture.sha:
        raise ValueError("Matched-budget pair belongs to another fixture")
    output={}
    for arm,selected in pair["selection"].items():
        if not selected:
            output[arm]={"status":"no-final-contract-candidate-at-matched-budget"}
            continue
        src=directory/owner.ARMS[arm]
        raw=owner.engine.regular(src)
        sha=owner.digest(raw)
        grade=owner.load(directory/f"{arm}-sealed"/"result.json")
        review=owner.load(directory/f"{arm}-review.json")
        if (sha!=selected["candidate_sha256"] or grade.get("candidate_sha256")!=sha or
                review.get("candidate_sha256")!=sha or review.get("fixture")!=fixture.sha or
                grade.get("partition")!="sealed" or grade.get("stage")!=3 or grade.get("arm")!=arm or
                grade.get("holdout_sha256")!=pair["holdout_sha256"]):
            raise ValueError("Sealed and review evidence must be for the frozen candidate and fixture")
        claims=review["groups"]
        if (not review.get("reviewer") or type(review.get("elapsed_seconds")) not in (int,float) or
                not 0<review["elapsed_seconds"]<86400 or set(claims)!=PROPERTY_NAMES):
            raise ValueError("The independent reviewer must report each property group")
        line_max=len(raw.decode().splitlines())
        verified=[]
        for name,item in claims.items():
            ranges=item["lines"]
            if item["status"] not in {"verified","contradicted","unknown"} or not item["reason"].strip():
                raise ValueError(f"Invalid review for {name}")
            if item["status"]=="verified" and not ranges:
                raise ValueError(f"No source evidence for {name}")
            if any(len(r)!=2 or not all(type(i) is int for i in r) or not 1<=r[0]<=r[1]<=line_max for r in ranges):
                raise ValueError(f"Out-of-range review evidence for {name}")
            if item["status"]=="verified":
                verified.append(name)
        observed=set(grade.get("verified_by_test",[]))
        if not observed<=PROPERTY_NAMES:
            raise ValueError("Unknown test groups")
        certified=observed.intersection(verified)
        output[arm]={"certified_groups":sorted(certified),"score":len(certified),"out_of":len(PROPERTY_NAMES),
                     "observed_groups":sorted(observed),"usd":selected["usd"],"attempt":selected["attempt"],
                     "unresolved":{name:item["status"] for name,item in claims.items() if name not in certified}}
    target=directory/"comparison.json"
    with target.open("x",encoding="utf-8") as file:
        json.dump({"basis":pair,"arms":output},file,indent=2,sort_keys=True)
        file.write("\n")
    print(target)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    freeze=sub.add_parser("select")
    freeze.add_argument("archive",type=Path)
    freeze.add_argument("output",type=Path)
    close=sub.add_parser("score")
    close.add_argument("directory",type=Path)
    args=parser.parse_args()
    if args.command=="select":
        select(args.archive,args.output)
    else:
        score(args.directory)


if __name__=="__main__":
    main()
