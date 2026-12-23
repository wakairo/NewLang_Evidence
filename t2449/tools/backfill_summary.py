#!/usr/bin/env python3
"""backfill.json と runs.json から、継承の割合、節約できるrunner分、採否までの時間を別々に出す。"""
import json, statistics as st, glob
from datetime import datetime
T = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
B = sorted(json.load(open("data/backfill.json")), key=lambda o: T(o["date"])); runs = json.load(open("runs.json"))
yes = [o for o in B if o["verdict"] == "継承できる"]
print("main", len(B), {v: sum(o["verdict"] == v for o in B) for v in ("継承できる", "できない", "判定不能")})
for o in B:
    if o["verdict"] != "継承できる":
        print("  ", o["date"][:16], o["sha"][:8], o["verdict"], "PR", o["pull"] and o["pull"]["number"], "|", (o["differences"] + o["missing"])[0][:230], f"(違い{len(o['differences'])} 欠け{len(o['missing'])})")
print("mainのrunner分 合計h %.0f / 継承できる分 h %.0f" % (sum(o["minutes"] for o in B) / 60, sum(o["minutes"] for o in yes) / 60))
print("継承できるのに、mainの必須が初回で失敗または取消し:")
for o in yes:
    bad = {n: (j["conclusion"], j["attempt"]) for n, j in o["main_jobs"].items() if j["conclusion"] != "success" or j["attempt"] > 1}
    if bad: print("  ", o["date"][:16], o["sha"][:8], bad)
print("PR側が再実行で合格したもの:", [(o["sha"][:8], o["pull"]["number"], n) for o in yes for n, j in o["pull"]["jobs"].items() if j["attempt"] > 1])
# 採否までの時間
P = {}
for f in glob.glob("../t2442/raw/pulls_*.json"):
    for p in json.load(open(f)): P[p["number"]] = p
ci, dec = [], []; pr = [r for r in runs if r["event"] == "pull_request" and r["wf"] == 374571247]
for o in B:
    if not o["pull"] or o["pull"]["number"] not in P: continue
    r = max((r for r in pr if r["head_sha"] == o["pull"]["head"]), key=lambda r: r["id"], default=None)
    if not r: continue
    jobs = [j for j in json.load(open(f"raw/jobs/{r['id']}.json"))["jobs"] if not j["name"].startswith("Early") and j["completed_at"]]
    end = max(T(j["completed_at"]) for j in jobs); ci.append((end - T(r["created_at"])) / 60); dec.append((T(P[o["pull"]["number"]]["merged_at"]) - end) / 60)
q = lambda x: f"中央値{st.median(x):.0f} [{min(x):.0f}〜{max(x):.0f}] 分 n={len(x)}"
print("採用したHEAD: CIの開始→完了", q(ci)); print("  CIの完了→merge", q(dec))
nxt = early = 0; starts = sorted(T(r["created_at"]) for r in pr)
for o in B:
    m = T(o["date"]); w = o["wait_min"]
    if not w: continue
    n = next((s for s in starts if s > m), None)
    if n: nxt += 1; early += n < m + w * 60
print(f"mainのCIの完了前に、次のPRのCIが始まっていた: {early}/{nxt}"); print("mainのCIの開始→完了", q([o["wait_min"] for o in B if o["wait_min"]]))
