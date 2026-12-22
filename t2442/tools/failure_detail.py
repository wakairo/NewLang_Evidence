#!/usr/bin/env python3
"""failures.json の各HEADについて、一部の構成だけが失敗した試験とbuildの失敗をログから短く抜く。
独立R由来の試験（名前が r で始まる）は、名前と状態だけにして中身は出さない。"""
import gzip, json, re
fj = [j for j in json.load(open("failjobs.json")) if j["run_attempt"] == 1 and j["conclusion"] == "failure"]
runs = {r["id"]: r for r in json.load(open("runs_all.json"))}
C = ["GCC", "GCC Release", "Clang", "UBSan", "ASan", "Production CHECK"]
def logs(sha, conf):
    for j in fj:
        n = "ASan" if j["name"].startswith("ASan") else "Production CHECK" if j["name"].startswith("Prod") else j["name"]
        if runs[j["run_id"]]["head_sha"] == sha and n == conf:
            yield j, [re.sub(r"^\S+Z ", "", l.rstrip()) for l in gzip.open(f"raw/logs/{j['id']}.log.gz", "rt", errors="replace")]
def show(sha, conf, test=None, n=9):
    for j, L in logs(sha, conf):
        if test:
            i = next((i for i, l in enumerate(L) if " Test " in l and f" {test} " in l and "Passed" not in l), None)
            if i is None: continue
            o = L[i:i + 1] if re.match(r"r\d", test) else L[i:i + n]
        else: o = [l for l in L if re.search(r"error:|FAILED:|undefined reference", l)][:4] or [l for l in L if "##[error]" in l][:2]
        print(f"   [{conf} job={j['id']}] " + "\n      ".join(x[:210] for x in o)); return
for o in json.load(open("data/failures.json")):
    part = {t: c for t, c in o["fails"].items() if len(c) < 5 and not (set(C) - set(c) <= {c2 for v in o["step"].values() for c2 in v} | {"Production CHECK"})}
    comp = {s: sorted(set(c)) for s, c in o["step"].items() if s.startswith("Configure")}
    if part or comp:
        print("##", o["date"][:10], o["sha"][:8], o["event"][:4], "step", {k[:22]: v for k, v in o["step"].items()})
        seen = set()
        for t, c in part.items():
            k = tuple(sorted(c)); print("  ", t, {a: b[:10] for a, b in c.items()})
            if k not in seen and "Timeout" not in c.values(): seen.add(k); show(o["sha"], k[0], t)
        for s, c in comp.items(): show(o["sha"], c[0])
