#!/usr/bin/env python3
"""期間の全体で存在した試験だけの合計と、後から増えた試験の合計を分け、日ごとの中央値で推移を見る。"""
import csv, gzip, json, statistics as st
from collections import defaultdict
J = {j["id"]: j for j in json.load(open("jobs.json")) if j["conclusion"] == "success" and j["run_attempt"] == 1}
runs = {r["id"]: r for r in json.load(open("runs.json"))}
G = {"GCC": ["GCC"], "Clang": ["Clang"], "UBSan": ["UBSan"], "ASan": ["ASan Heavy", "ASan Light A", "ASan Light B"]}
inv = {n: g for g, v in G.items() for n in v}
t = defaultdict(lambda: defaultdict(dict))
for r in csv.DictReader(gzip.open("data/tests.tsv.gz", "rt"), delimiter="\t"):
    j = J.get(int(r["job"]))
    if j and j["name"] in inv and r["status"] == "Passed": t[inv[j["name"]]][j["run_id"]][r["test"]] = float(r["sec"])
for g, rs in t.items():
    rs = {k: v for k, v in rs.items() if len(v) > 1400}
    core = set.intersection(*(set(v) for v in rs.values())); day = defaultdict(list)
    for k, v in rs.items(): c = sum(v[x] for x in core); day[runs[k]["created_at"][:10]].append((len(v), c, sum(v.values()) - c))
    print(g, "全期間に共通の試験", len(core))
    for d, x in sorted(day.items()): print("  ", d, f"n={len(x)} 試験数={max(a[0] for a in x)} 共通={st.median(a[1] for a in x):.0f}s [{min(a[1] for a in x):.0f}-{max(a[1] for a in x):.0f}] 追加分={st.median(a[2] for a in x):.0f}s")
