import csv
from collections import Counter
import gzip
import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parent
pre = root / "inputs/cycle22-f/preparation"

def jsonlines(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt") as handle:
        return {(r["group"], r["name"]): r for r in map(json.loads, handle)}

def tsv(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt") as handle:
        return {r["path"]:r for r in csv.DictReader(handle, delimiter="\t")}

def f_compare():
    base = tsv(pre/"public-baseline.tsv.gz")
    new = tsv(root/"f-public-candidate.tsv")
    assert set(base) == set(new) and len(new) == 20389
    assert all(base[k]["source_sha256"] == new[k]["source_sha256"] for k in base)
    result = {}
    for m in ("check", "emit"):
        a = [k for k in new if (base[k][m+"_exit"] == "0")]
        newaccepted = [k for k in new if new[k][m+"_exit"] == "0"]
        lost = [k for k in a if new[k][m+"_exit"] != "0"]
        added = [k for k in newaccepted if base[k][m+"_exit"] != "0"]
        same = [k for k in base if base[k][m+"_exit"] == new[k][m+"_exit"]]
        result[m] = dict(base=Counter(v[m+"_exit"] for v in base.values()),
                         candidate=Counter(v[m+"_exit"] for v in new.values()),
                         lost=lost, new=added,
                         first_error_changes=[k for k in new if any(
                             base[k][f"{m}_{j}"] != new[k][f"{m}_{j}"] for j in ("code","line"))],
                         emitted_digest_changes=[k for k in a if k in newaccepted and
                             base[k]["emit_c_sha256"] != new[k]["emit_c_sha256"]] if m=="emit" else [],
                         metrics={l:{u:round(sum(float(d[k][m+"_"+u]) for k in same),3)
                                    for u in ("wall_s","cpu_s")} |
                                    {"rss_kib":max(int(d[k][m+"_max_rss_kib"]) for k in same)}
                                  for l,d in (("base",base),("candidate",new))})
    return result

def t_compare():
    base=jsonlines(root/"tdata/baseline-public.jsonl.gz")
    new=jsonlines(root/"t-public-candidate.jsonl")
    assert len(base)==43269 and set(new)<=set(base)
    if "--partial" not in sys.argv:
        assert base.keys()==new.keys()
    assert all(base[k]["sha256"]==new[k]["sha256"] for k in new)
    out={}
    for cohort in ("all","editing","fixed","good","bad","limits"):
        keys=[k for k in new if cohort=="all" or k[0].split("/")[0]==cohort]
        if not keys: continue
        out[cohort]={}
        for m in ("check","emit"):
            before=lambda k:base[k][m]
            after=lambda k:new[k][m]
            accepted=lambda r:r["outcome"]=="accept"
            same=[k for k in keys if before(k)["outcome"]==after(k)["outcome"]]
            timed=[k for k in same if after(k)["cpu_s"]>=0.5 and
                   after(k)["cpu_s"]>1.2*before(k)["cpu_s"]]
            rss_limit=lambda k:max(1.2*before(k)["peak_rss_kib"],256*1024)
            memory=[k for k in same if after(k)["peak_rss_kib"] > rss_limit(k)]
            timed_keys=set(timed)
            near_time=[k for k in same if k not in timed_keys and
                       after(k)["cpu_s"]>0.3 and after(k)["cpu_s"]>1.15*before(k)["cpu_s"]]
            near_memory=[k for k in same if 0.97*rss_limit(k)<=after(k)["peak_rss_kib"]<=rss_limit(k)]
            metrics={}
            for name,d in (("base",base),("candidate",new)):
                metrics[name]={
                    "wall_s":round(sum(d[k][m]["wall_s"] for k in same),3),
                    "cpu_s":round(sum(d[k][m]["cpu_s"] for k in same),3),
                    "max_rss_kib":max((d[k][m]["peak_rss_kib"] for k in same),default=0),
                }
            for name,f in (("base",before),("candidate",after)):
                metrics[name]["outcomes"]=Counter(f(k)["outcome"] for k in keys)
            out[cohort][m]=dict(n=len(keys),metrics=metrics,
                lost=[k for k in keys if accepted(before(k)) and not accepted(after(k))],
                new=[k for k in keys if accepted(after(k)) and not accepted(before(k))],
                wrong=[k for k in keys if new[k]["oracle"]["kind"]=="bad" and accepted(after(k))],
                known_bad=sum(new[k]["oracle"]["kind"]=="bad" for k in keys),
                first_diagnostics=[k for k in keys if before(k)["first_diagnostic"]!=after(k)["first_diagnostic"]],
                first_errors=[k for k in keys if before(k)["first_error"]!=after(k)["first_error"]],
                outcome_changes=[k for k in keys if before(k)["outcome"]!=after(k)["outcome"]],
                exit_changes=[k for k in keys if before(k)["rc"]!=after(k)["rc"]],
                c_presence_changes=[k for k in keys if
                    before(k).get("c_present") != after(k).get("c_present")],
                timing_flags=[(k,before(k)["cpu_s"],after(k)["cpu_s"]) for k in timed],
                memory_flags=[(k,before(k)["peak_rss_kib"],after(k)["peak_rss_kib"]) for k in memory],
                near_timing_flags=[(k,before(k)["cpu_s"],after(k)["cpu_s"]) for k in near_time],
                near_memory_flags=[(k,before(k)["peak_rss_kib"],after(k)["peak_rss_kib"]) for k in near_memory])
    return out

f = f_compare()
t = t_compare()
suffix="-partial" if "--partial" in sys.argv else ""
(root/("comparison"+suffix+".json")).write_text(json.dumps(dict(f=f,t=t),indent=2)+"\n")
for m,row in f.items():
    print("F",m,{k:len(v) if isinstance(v,list) else v for k,v in row.items()})
for cohort,rows in t.items():
    for m,row in rows.items():
        print("T",cohort,m,{k:len(v) if isinstance(v,list) else v for k,v in row.items()})
        for name in ("lost","new","wrong","first_errors","memory_flags"):
            if row[name]:
                print(name,row[name][:12])
