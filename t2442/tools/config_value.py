#!/usr/bin/env python3
"""構成の組ごとの、結果の食い違いと、sanitizerだけの指摘。初回だけ。failures.json と runs_all.json を使う。"""
import gzip, json, os, re
from collections import Counter, defaultdict
F = json.load(open("data/failures.json")); runs = {r["id"]: r for r in json.load(open("runs_all.json"))}
fe = {(r["head_sha"], r["event"]): r["conclusion"] for r in runs.values() if r["wf"] == 384152601 and r["run_attempt"] == 1}
cv = {(r["head_sha"], r["event"]): r["conclusion"] for r in runs.values() if r["wf"] == 374571247 and r["run_attempt"] == 1}
print("GCC(Debug) と Production CHECK の試験結果の食い違い (両方が試験まで進んだHEAD)")
both = 0
for o in F:
    k = (o["sha"], o["event"]); bad = {c for s, c in ((s, c) for s, v in o["step"].items() for c in v)}
    g = o["conf"].get("GCC", [cv.get(k)]); p = o["conf"].get("Production CHECK", [fe.get(k)])
    if not {g[0], p[0]} <= {"success", "failure"} or bad & {"GCC", "Production CHECK"}: continue
    both += 1
    for t, c in o["fails"].items():
        if ("GCC" in c) != ("Production CHECK" in c): print("  ", o["date"][:10], o["sha"][:8], t, c)
print("  比べたHEAD", both)
print("\nsanitizerの指摘 (ログの ERROR/ runtime error の最初の行)")
seen = Counter()
for j in json.load(open("failjobs.json")):
    if j["conclusion"] != "failure" or j["run_attempt"] != 1 or not (j["name"].startswith("ASan") or j["name"] == "UBSan"): continue
    p = f"raw/logs/{j['id']}.log.gz"
    if not os.path.exists(p): continue
    r = runs[j["run_id"]]
    for l in gzip.open(p, "rt", errors="replace"):
        m = re.search(r"ERROR: (AddressSanitizer|LeakSanitizer): (\S+)|(\S+/src/\S+?:\d+):\d+: runtime error: (.{0,80})", l)
        if m: seen[r["created_at"][:10], r["head_sha"][:8], "ASan" if j["name"].startswith("ASan") else "UBSan", m[2] or f"{m[3].split('/src/')[-1]} {m[4]}"] += 1
H = {(o["sha"][:8]): o for o in F}
for k, n in sorted(seen.items()):
    o = H[k[1]]; print("  ", *k, f"x{n}", "| 他に試験が失敗した構成:", sorted({c for t in o["fails"].values() for c in t} - {k[2]}))
