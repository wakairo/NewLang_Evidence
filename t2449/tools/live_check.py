#!/usr/bin/env python3
"""#2450 のCIが実際に出した記録を、PR側としてそのまま判定規則に通す。main側は同じ記録とtreeで代用する（mergeしたと仮定）。
live_check.py REPO_DIR MERGED_TREE_SHA"""
import json, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1] + "/.github/ci-evidence"); import inherit
gh = inherit.Github("wakairo/newlang_compiler"); head = "8d4c6b8efd571fdc7558b5430be144d851c4cc98"
req = inherit.required_checks(gh); jobs, _ = inherit.latest_jobs(gh, head, "pull_request")
P = {"number": 2450, "head": head, "head_tree": gh.json(f"git/commits/{head}")["tree"]["sha"], "jobs": {n: inherit.job_facts(gh, jobs[n]) for n in req}}
llvm, fe = P["jobs"]["GCC"]["environment"]["same"], next(j for n, j in P["jobs"].items() if n.startswith("Prod"))["environment"]["same"]
M = {"tree": P["head_tree"], "required": req, "environments": {n: fe if n.startswith("Prod") else llvm for n in req},
     "workflows": inherit.workflow_facts(open(f"{sys.argv[1]}/.github/workflows/{w}").read() for w in inherit.WORKFLOWS)}
print("そのまま:", inherit.decide(M, P)); M2 = dict(M, tree="0" * 40); v = inherit.decide(M2, P); print("mainのtreeだけ変更:", v[0], len(v[1]), "件の違い")
json.dump(P, open("data/pr2450_records.json", "w"), ensure_ascii=False, indent=1)
