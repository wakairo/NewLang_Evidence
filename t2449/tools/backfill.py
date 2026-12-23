#!/usr/bin/env python3
"""過去のmainへのpushに、PR #2450 の判定規則（inherit.decide）をそのまま当てる。
記録の行がない古いログから、同じ意味の値を取り出して渡す。main側は、実際に走ったmainのjobのログを使う。
使い方: backfill.py REPO_DIR LOGDIR... > 結果   （REPO_DIRは#2450のcheckoutで、mainの履歴を持つこと）"""
import gzip, json, os, re, subprocess, sys, threading
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
sys.dont_write_bytecode = True
repo, logdirs = sys.argv[1], sys.argv[2:]
sys.path.insert(0, repo + "/.github/ci-evidence")
import inherit
git = lambda *a: subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True).stdout
TEST = re.compile(r"\d+/(\d+) Test\s+#\d+: (\S+) \.*\s*(Passed|\*\*\*|\S)")

class Cached(inherit.Github):
    def raw(self, path):
        m = re.fullmatch(r"actions/jobs/(\d+)/logs", path)
        for d in logdirs if m else ():
            p = f"{d}/{m[1]}.log.gz"
            if os.path.exists(p) and os.path.getsize(p) > 100: return gzip.open(p).read()
        p = "cache/" + sha256(path.encode()).hexdigest()[:24] + ".gz"
        if not os.path.exists(p):
            r = super().raw(path)
            if r is None: return None
            if b'"in_progress"' in r or b'"queued"' in r: return r  # 実行中のものは保存しない
            t = p + str(threading.get_ident()); gzip.open(t, "wb", 1).write(r); os.replace(t, p)
        return gzip.open(p).read()

gh = Cached("wakairo/newlang_compiler")
def legacy(job, main_sha=None):
    """1つのjobから、record.py が記録するのと同じ意味の値。取れなければNone。"""
    f = inherit.job_facts(gh, job)
    raw = gh.raw(f"actions/jobs/{job['id']}/logs") if job["conclusion"] == "success" else None
    t = (raw or b"").decode("utf-8", "replace"); g = lambda p: (m := re.search(p, t)) and m[1]
    image = g(r"Image: ubuntu-24\.04\r?\n\S+ Version: (\S+)")
    apt = sorted(set(re.findall(r"Z Setting up (\S+ \(\S+\))", t)))
    done = job["name"].startswith("Production") or "T757 A1 apt_seconds=" in t
    merge = g(r"\+([0-9a-f]{40}):refs/remotes/pull/\d+/merge")
    commit = main_sha or merge
    c = gh.json(f"git/commits/{commit}") if commit else None
    f["environment"] = {"commit": commit, "tree": c and c["tree"]["sha"], "same": {
        "image_version": image, "cpus": g(r"Z T753 runner nproc=(\d+)"),
        # imageの版が同じなら最初のpackageは同じなので、aptが入れた差分を足せば全体が決まる
        "packages_sha256": sha256("\n".join([image, *apt]).encode()).hexdigest() if image and done else None,
        "version:compiler": g(r"C compiler identification is (.+)"), "version:gcc-package": next((a for a in apt if re.match(r"gcc-1\d ", a)), "imageのまま") if t else None,
        "version:git": g(r"Z git version (\S+)"), "version:runner": g(r"Current runner version: '([^']+)'")}}
    rows = TEST.findall(t); names = sorted(r[1] for r in rows); inv = g(r"Z ASan inventory count=(\d+)")
    total = int(inv or (rows[0][0] if rows else 0)); h = sha256("\n".join(names).encode()).hexdigest()
    f["results"] = rows and {"registered": total, "executed": len(set(names)), "passed": sum(r[2] == "Passed" for r in rows),
                             "executed_sha256": h, "registered_sha256": h if len(set(names)) == total else "件数が違う"} or None
    f["minutes"] = (T(job["completed_at"]) - T(job["started_at"])) / 60 if job["completed_at"] else None
    return f
from datetime import datetime
T = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
required = inherit.required_checks(gh)
def judge(sha):
    parents = git("log", "-1", "--format=%P", sha).split(); tree = git("rev-parse", sha + "^{tree}").strip()
    mine, _ = inherit.latest_jobs(gh, sha, "push"); ours = {n: legacy(mine[n], sha) for n in required if n in mine}
    main = {"sha": sha, "tree": tree, "required": required, "environments": {n: j["environment"]["same"] for n, j in ours.items()},
            "workflows": inherit.workflow_facts(git("show", f"{sha}:.github/workflows/{w}") for w in inherit.WORKFLOWS)}
    pull = inherit.merged_pull(gh, sha, parents); facts = None
    if pull:
        head = pull["head"]["sha"]; jobs, _ = inherit.latest_jobs(gh, head, "pull_request"); c = gh.json(f"git/commits/{head}")
        facts = {"number": pull["number"], "head": head, "head_tree": c and c["tree"]["sha"], "jobs": {n: legacy(jobs[n]) for n in required if n in jobs}}
    v, d, m = inherit.decide(main, facts)
    done = [T(mine[n]["completed_at"]) for n in required if n in mine and mine[n]["completed_at"]]
    return dict(sha=sha, date=git("log", "-1", "--format=%cI", sha).strip(), verdict=v, differences=d, missing=m, pull=facts, main=main, main_jobs=ours,
                minutes=sum(j["minutes"] or 0 for j in ours.values()), wait_min=(max(done) - min(T(j["created_at"]) for j in mine.values())) / 60 if done else None)
if __name__ == "__main__":
    shas = [l for l in sys.stdin.read().split()]
    with ThreadPoolExecutor(6) as p: out = list(p.map(judge, shas))
    json.dump(out, open("data/backfill.json", "w"), ensure_ascii=False, indent=0)
    print(Counter(o["verdict"] for o in out))
    k = Counter()
    for o in out:
        for s in {re.sub(r"^.*?: ", "", re.sub(r"(main=| が ).*", "", x)) for x in o["differences"]}: k["違い " + s] += 1
        for s in {re.sub(r"^(Production CHECK[^:]*|GCC Release|GCC|Clang|UBSan|ASan \w+( \w)?): ", "", x) for x in o["missing"]}: k["欠け " + s] += 1
    for a, b in k.most_common(): print("  ", b, a)
