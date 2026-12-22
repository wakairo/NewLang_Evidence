#!/usr/bin/env python3
"""runs.json, jobs.json, joblog.json, tests.tsv.gz から費用を集計する。
runner分 = jobの開始から終了まで。経過 = そのHEADの必須runの最初の作成から、必須8件が最後に終わるまで。"""
import gzip, json, statistics as st, sys
from collections import defaultdict
from datetime import datetime
T = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
runs = {r["id"]: r for r in json.load(open("runs.json"))}
jl = {j["id"]: j for j in json.load(open("data/joblog.json"))}
jobs = [j for j in json.load(open("jobs.json")) if j["started_at"] and j["completed_at"]]
# 「失敗したjobだけ再実行」では、再実行していないjobの行も attempt 2 に写される。開始が作成より前の行がそれで、費用ではないので除く。
jobs = [j for j in jobs if j["run_attempt"] == 1 or j["started_at"] >= j["created_at"]]
REQ = {"GCC", "GCC Release", "Clang", "UBSan", "ASan Heavy", "ASan Light A", "ASan Light B",
       "Production CHECK + C17/native reference (NO LLVM; PARTIAL)"}
S = lambda n: n.replace(" + C17/native reference (NO LLVM; PARTIAL)", "")
for j in jobs:
    r = runs[j["run_id"]]
    j.update(sha=r["head_sha"], event=r["event"], req=j["name"] in REQ, min=(T(j["completed_at"]) - T(j["started_at"])) / 60,
             wait=(T(j["started_at"]) - T(j["created_at"])) / 60, log=jl.get(j["id"], {}))
heads = defaultdict(list)
for j in jobs:
    if j["req"]: heads[j["sha"], j["event"]].append(j)
def q(x, p): x = sorted(x); return x[min(len(x) - 1, int(p * len(x)))]
out = []
for (sha, ev), js in heads.items():
    rs = {j["run_id"] for j in js}; a1 = [j for j in js if j["run_attempt"] == 1]
    if len({j["name"] for j in a1}) < 8: continue
    start = min(T(runs[i]["created_at"]) for i in rs)
    slow = max(a1, key=lambda j: T(j["completed_at"]))
    out.append(dict(sha=sha, event=ev, start=start, branch=runs[js[0]["run_id"]]["head_branch"], total=sum(j["min"] for j in js), a1=sum(j["min"] for j in a1),
        rerun=sum(j["min"] for j in js if j["run_attempt"] > 1), wall1=(max(T(j["completed_at"]) for j in a1) - start) / 60,
        wall=(max(T(j["completed_at"]) for j in js) - start) / 60, slow=S(slow["name"]), slowmin=slow["min"], slowwait=slow["wait"],
        concl="success" if all(j["conclusion"] == "success" for j in a1) else ("cancelled" if any(j["conclusion"] == "cancelled" for j in a1) else "failure"),
        ntests=max((j["log"].get("total") or 0) for j in js if S(j["name"]) == "GCC"),
        early=sum(j["min"] for j in jobs if j["sha"] == sha and j["event"] == ev and not j["req"])))
out.sort(key=lambda x: x["start"])
json.dump(out, open("data/heads.json", "w"), indent=0)
if __name__ == "__main__":
    print("== HEADごと (全期間 / 直近)"); 
    for ev in ("pull_request", "push"):
        for lab, sel in (("all", out), ("last7d", [x for x in out if x["start"] > max(o["start"] for o in out) - 7 * 86400])):
            for c in ("success", "failure", "cancelled"):
                x = [o for o in sel if o["event"] == ev and o["concl"] == c]
                if x: print(ev, lab, c, len(x), *(f"{k} med {st.median(o[k] for o in x):.0f} p90 {q([o[k] for o in x], .9):.0f} max {max(o[k] for o in x):.0f};" for k in ("a1", "wall1", "slowwait")), "sum_h %.0f" % (sum(o["total"] for o in x) / 60), "early_h %.0f" % (sum(o["early"] for o in x) / 60))
    print("== 日ごと 成功した初回のみ: 件数 試験数 runner分 経過分 最遅")
    day = defaultdict(list)
    for o in out:
        if o["concl"] == "success": day[datetime.utcfromtimestamp(o["start"] ).strftime("%m-%d")].append(o)
    for d, x in sorted(day.items()):
        c = defaultdict(int)
        for o in x: c[o["slow"]] += 1
        print(d, len(x), f"{min(o['ntests'] for o in x)}-{max(o['ntests'] for o in x)}", *(f"{st.median(o[k] for o in x):.0f}" for k in ("a1", "wall1")), dict(c))
    print("== jobごと(直近7日, 成功): n, 分 med/p90/max, build秒, ctest秒 med, 待ち分 med/p90/max")
    lim = max(o["start"] for o in out) - 7 * 86400
    for n in sorted({j["name"] for j in jobs}):
        x = [j for j in jobs if j["name"] == n and j["conclusion"] == "success" and T(j["created_at"]) > lim]
        m = [j["min"] for j in x]; w = [j["wait"] for j in x]
        g = lambda k: [j["log"][k] for j in x if j["log"].get(k)]
        print(S(n), len(x), f"{st.median(m):.1f}/{q(m,.9):.1f}/{max(m):.1f}", *(f"{st.median(g(k)):.0f}" if g(k) else "-" for k in ("build", "ctest", "test_sum")), f"wait {st.median(w):.1f}/{q(w,.9):.1f}/{max(w):.1f}")
    tot = {e: sum(o["total"] for o in out if o["event"] == e) / 60 for e in ("pull_request", "push")}
    print("== 合計runner時間(h)", {k: round(v) for k, v in tot.items()}, f"main比 {tot['push'] / sum(tot.values()):.0%}", "再実行(h) %.1f" % (sum(o["rerun"] for o in out) / 60))
    print("== 再実行した必須job"); 
    for j in jobs:
        if j["run_attempt"] > 1: print(j["event"], j["sha"][:8], j["run_attempt"], S(j["name"]), j["conclusion"], f"{j['min']:.1f}", j["created_at"])
    print("== 直近"); 
    for o in out[-22:]: print(datetime.utcfromtimestamp(o["start"]).strftime("%m-%dT%H:%M"), o["event"], o["sha"][:8], o["concl"], o["ntests"], *(f"{o[k]:.0f}" for k in ("a1", "rerun", "wall1", "wall")), o["slow"], f"{o['slowmin']:.0f} wait {o['slowwait']:.1f}", o["branch"][:30])
