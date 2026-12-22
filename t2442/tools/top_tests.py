#!/usr/bin/env python3
"""直近7日の成功した初回jobで、試験ごとの所要時間、上限に対する比、時間の集中度を出す。"""
import csv, gzip, json, re, statistics as st
from collections import defaultdict
J = {j["id"]: j for j in json.load(open("jobs.json")) if j["conclusion"] == "success" and j["run_attempt"] == 1 and j["created_at"] >= "2026-12-15T15"}
S = lambda n: n.split(" +")[0]
d = defaultdict(lambda: defaultdict(list)); nj = defaultdict(set)
for r in csv.DictReader(gzip.open("data/tests.tsv.gz", "rt"), delimiter="\t"):
    j = J.get(int(r["job"]))
    if j and r["status"] == "Passed": c = S(j["name"]); d[c][r["test"]].append(float(r["sec"])); nj[c].add(j["id"])
lim = {}
for s in "abh":
    for t in json.load(open(f"raw/asan/{s}/selection.json"))["tests"]:
        p = {x["name"]: x["value"] for x in t["properties"]}; lim[t["name"]] = p.get("TIMEOUT", 1500)
med = {c: {t: st.median(x) for t, x in v.items()} for c, v in d.items()}
print("job n | 1回の合計秒(中央値の和) | 上位10/50/100件の割合 | 1秒未満の件数")
for c, m in sorted(med.items()):
    s = sorted(m.values(), reverse=True); print(c, len(nj[c]), "|", round(sum(s)), "|", *(f"{100*sum(s[:k])/sum(s):.0f}%" for k in (10, 50, 100)), "|", sum(x < 1 for x in s), "/", len(s))
tot = defaultdict(float); by = defaultdict(dict)
for c, m in med.items():
    k = "ASan" if c.startswith("ASan") else c
    for t, x in m.items(): tot[t] += x; by[t][k] = x
print("\n全構成の合計が多い試験"); C = ["ASan", "UBSan", "Clang", "GCC", "GCC Release", "Production CHECK"]
print("試験", *C, "合計")
for t in sorted(tot, key=tot.get, reverse=True)[:15]: print(t, *(f"{by[t].get(c, 0):.0f}" for c in C), f"{tot[t]:.0f}")
print("\nASanで、最長/上限が大きい試験 (現行の上限)")
A = {t: x for c in d if c.startswith("ASan") for t, x in d[c].items()}
r = sorted(((max(x) / lim[t], st.median(x) / lim[t], t, len(x), st.median(x), max(x), lim[t]) for t, x in A.items() if t in lim), reverse=True)
for x in r[:12]: print(f"{x[2]} n={x[3]} med={x[4]:.0f} max={x[5]:.0f} limit={x[6]:.0f} med比={x[1]:.0%} max比={x[0]:.0%}")
print("max比60%超:", sum(x[0] > .6 for x in r), " med比60%超:", sum(x[1] > .6 for x in r))
g = defaultdict(float); ng = defaultdict(int)
for t, x in tot.items():
    k = "oom/rollback" if re.search(r"oom|rollback|fault", t) else "native" if "native" in t else "その他integration" if "integration" in t else "その他unit"
    g[k] += x; ng[k] += 1
print("\n種類ごとの合計秒", {k: (ng[k], round(v), f"{100*v/sum(g.values()):.0f}%") for k, v in g.items()})
