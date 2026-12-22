#!/usr/bin/env python3
"""mainへのpushが、直前にPRで合格した内容（git tree）と同じかを調べる。
PRのCIは refs/pull/N/merge を試すので、PR側のtreeはログの「HEAD is now at」のmerge commitから、親の組で突き合わせる。
使い方: trees.py REPO_DIR"""
import glob, gzip, json, re, subprocess, sys
g = lambda *a: subprocess.run(["git", "-C", sys.argv[1], *a], capture_output=True, text=True).stdout.strip()
runs = [r for r in json.load(open("runs.json")) if r["wf"] == 374571247]
pr = {}
for r in runs:
    if r["event"] == "pull_request" and r["conclusion"] == "success": pr.setdefault(r["head_sha"], r)
n = same = unk = 0; diff = []
for r in runs:
    if r["event"] != "push": continue
    n += 1; ps = g("log", "-1", "--format=%P", r["head_sha"]).split(); t = g("rev-parse", r["head_sha"] + "^{tree}")
    if len(ps) == 2 and ps[1] in pr:
        # PRの試験対象 = merge(base=ps[0], head=ps[1])。headがbaseを含めば、そのtreeはheadのtreeと同じ
        ht = g("rev-parse", ps[1] + "^{tree}"); upd = subprocess.run(["git", "-C", sys.argv[1], "merge-base", "--is-ancestor", ps[0], ps[1]]).returncode == 0
        if ht == t and upd: same += 1
        else: diff.append((r["head_sha"][:8], "tree差あり" if ht != t else "headがbaseを含まない", r["conclusion"], r["created_at"]))
    else: unk += 1; diff.append((r["head_sha"][:8], "合格したPRのHEADが親にない", r["conclusion"], r["created_at"]))
print(f"push {n}件: PRで合格済みと同一tree {same}, それ以外 {len(diff)}"); [print("  ", *d) for d in diff]
