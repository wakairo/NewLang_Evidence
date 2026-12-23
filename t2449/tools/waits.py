#!/usr/bin/env python3
"""jobの作成→開始の待ちと、そのとき動いていたjob数。mainのjobがなければ待たずに済んだ可能性があるかを見る。"""
import json, statistics as st
from datetime import datetime
T = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
R = {r["id"]: r for r in json.load(open("runs_all.json"))}
J = [j for j in json.load(open("jobs_all.json")) if j["started_at"] and j["completed_at"] and j["run_id"] in R and (j["run_attempt"] == 1 or j["started_at"] >= j["created_at"]) and j["conclusion"] != "skipped"]
for j in J: j["ev"] = R[j["run_id"]]["event"]; j["c"], j["s"], j["e"] = (T(j[k]) for k in ("created_at", "started_at", "completed_at")); j["w"] = (j["s"] - j["c"]) / 60
ev = sorted([(j["s"], 1) for j in J] + [(j["e"], -1) for j in J]); n = peak = 0
for _, d in ev: n += d; peak = max(peak, n)
print("期間", min(j["created_at"] for j in J), max(j["created_at"] for j in J), "job", len(J), "同時実行の最大", peak)
for e in ("pull_request", "push"):
    x = [j for j in J if j["ev"] == e]; print(e, len(x), "待ち中央値%.1f分" % st.median(j["w"] for j in x), "1分超", sum(j["w"] > 1 for j in x), "5分超", sum(j["w"] > 5 for j in x), "最大%.1f" % max(j["w"] for j in x))
def at(t, e): return sum(k["s"] <= t < k["e"] for k in J if k["ev"] == e)
W = [j for j in J if j["ev"] == "pull_request" and j["w"] > 1]; b = 0; tot = 0; heads = {}
for j in W:
    t = j["s"] - 1; j["m"], j["p"] = at(t, "push"), at(t, "pull_request"); 
    if j["m"]: b += 1; tot += j["w"]; heads.setdefault(R[j["run_id"]]["head_sha"][:8], []).append(j)
print("1分超待ったPRのjob", len(W), "うちmainのjobが動いていた", b, "その待ちの合計%.0f分" % tot, "HEAD", len(heads))
for h, x in heads.items(): print("  ", x[0]["created_at"][:16], h, "job", len(x), "最長の待ち%.1f分" % max(j["w"] for j in x), "開始直前に動いていたjob main", max(j["m"] for j in x), "PR", max(j["p"] for j in x))
print("mainが動いていないのに待った", [(R[j["run_id"]]["head_sha"][:8], round(j["w"], 1), j["p"]) for j in W if not j["m"]][:12])
