#!/usr/bin/env python3
"""失敗した必須jobを、構成×失敗した試験で突き合わせ、「1つの構成だけで見つかった失敗」を数える。
初回(attempt 1)だけ。ASanの分割jobは ASan にまとめる。取消しで結果の無い構成があるHEADは『不明』に分ける。"""
import glob, gzip, json, os, re, sys
from collections import Counter, defaultdict
from multiprocessing import Pool
sys.path.insert(0, "tools"); import parse_logs
runs = {r["id"]: r for r in json.load(open("runs_all.json"))}
J = [j for j in json.load(open("failjobs.json")) if j["run_attempt"] == 1]
def conf(n):
    if n.startswith("ASan"): return "ASan"
    return "Production CHECK" if n.startswith("Production") else n
CONF = ["GCC", "GCC Release", "Clang", "UBSan", "ASan", "Production CHECK"]
def f(j):
    p = f"raw/logs/{j['id']}.log.gz"
    if not os.path.exists(p): return j["id"], None, None, []
    d, rows = parse_logs.one(p)
    return j["id"], d, sorted({(r[1], r[2]) for r in rows if r[2] != "Passed"}), d.get("errors", [])
if __name__ == "__main__":
    fj = [j for j in J if j["conclusion"] == "failure"]
    with Pool() as p: res = {r[0]: r[1:] for r in p.imap(f, fj, 8)}
    head = defaultdict(lambda: dict(conf=defaultdict(list), fails=defaultdict(dict), step=defaultdict(list)))
    for j in J:
        r = runs[j["run_id"]]; h = head[r["head_sha"], r["event"]]; c = conf(j["name"])
        h["conf"][c].append(j["conclusion"]); h["date"] = r["created_at"]; h["title"] = r["title"]; h["branch"] = r["head_branch"]
        if j["conclusion"] == "failure":
            d, t, e = res[j["id"]]
            st = next((s["name"] for s in j["steps"] if s["conclusion"] == "failure"), "?")
            if t:
                for n, s in t: h["fails"][n][c] = s
            else: h["step"][st].append(c)
    out = []
    for (sha, ev), h in sorted(head.items(), key=lambda x: x[1]["date"]):
        out.append(dict(sha=sha, event=ev, date=h["date"], branch=h["branch"], title=h["title"], conf={c: v for c, v in h["conf"].items()},
                        fails=h["fails"], step=h["step"]))
    json.dump(out, open("data/failures.json", "w"), ensure_ascii=False, indent=0)
    print("失敗HEAD", len(out), "うち試験の失敗あり", sum(bool(o["fails"]) for o in out), "それ以外の工程で失敗あり", sum(bool(o["step"]) for o in out))
    print("工程の失敗", Counter((s, tuple(sorted(set(c)))) for o in out for s, c in o["step"].items()).most_common(30))
    pat = Counter()
    for o in out:
        cs = {c for t in o["fails"].values() for c in t}
        if cs: pat[tuple(c for c in CONF if c in cs)] += 1
    print("試験が失敗したHEADの、構成の組");  [print("  ", n, p) for p, n in pat.most_common(40)]
    print("== 失敗の構成が1つだけの試験を含むHEAD")
    for o in out:
        u = defaultdict(list)
        for t, c in o["fails"].items():
            if len(c) == 1: u[next(iter(c))].append((t, next(iter(c.values()))[:12]))
        for c, t in u.items():
            others = {k: Counter(v).most_common() for k, v in o["conf"].items() if k != c}
            miss = [k for k in CONF if k != c and (k not in o["conf"] or set(o["conf"][k]) & {"cancelled", "skipped"})]
            print(o["date"][:10], o["sha"][:8], o["event"][:4], c, len(t), t[:3], "欠け:" + ",".join(miss) if miss else "")
