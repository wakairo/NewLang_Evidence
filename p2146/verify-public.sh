#!/usr/bin/env bash
set -euo pipefail
repo=repos/wakairo/NewLang_Compiler
number=$1
base=86f87d8581077db72fdc768fc6af1fabe8f42932
head=a69ff178dab0b3f19b8f87cc2bd934f461ab71f5
tree=4ac28407398be43ab0f6678dd862f73d4b446d6a
parent=d3e9984459bd338588bdaa209c5408432b77bd27
branch=p2146-owned-call-rule

gh api "$repo/git/ref/heads/main" > receipts/public-base.get.json
jq -e --arg b "$base" '.object.sha==$b' receipts/public-base.get.json >/dev/null
gh api "$repo/git/ref/heads/$branch" > receipts/public-ref.get.json
jq -e --arg h "$head" '.object.sha==$h' receipts/public-ref.get.json >/dev/null
gh api "$repo/git/commits/$head" > receipts/public-head.get.json
jq -e --arg h "$head" --arg t "$tree" --arg p "$parent" \
    '.sha==$h and .tree.sha==$t and [.parents[].sha]==[$p]' receipts/public-head.get.json >/dev/null
gh api "$repo/git/commits/$parent" > receipts/public-first-commit.get.json
jq -e --arg b "$base" --arg t 7b90d73100e43a6880a5494f01f65ed9af2c93e6 \
    '.tree.sha==$t and [.parents[].sha]==[$b]' receipts/public-first-commit.get.json >/dev/null

for attempt in {1..24}; do
    gh api "$repo/pulls/$number" > receipts/public-pr.get.json
    jq -e --arg h "$head" --arg r "$branch" --arg b "$base" --argjson n "$number" \
        '.number==$n and .head.sha==$h and .head.ref==$r and .base.ref=="main" and .base.sha==$b and .draft and .state=="open"' \
        receipts/public-pr.get.json >/dev/null
    synthetic=$(jq -r '.merge_commit_sha // empty' receipts/public-pr.get.json)
    if [[ "$synthetic" =~ ^[a-f0-9]{40}$ ]]; then break; fi
    sleep 2
done
[[ "$synthetic" =~ ^[a-f0-9]{40}$ ]]
gh api "$repo/git/commits/$synthetic" > receipts/public-synthetic.get.json
jq -e --arg m "$synthetic" --arg t "$tree" --arg b "$base" --arg h "$head" \
    '.sha==$m and .tree.sha==$t and [.parents[].sha]==[$b,$h]' receipts/public-synthetic.get.json >/dev/null
gh api "$repo/pulls/$number/files?per_page=100" > receipts/public-files.get.json
python3 - "$base" "$head" <<'PY'
import json
from pathlib import Path
import subprocess
import sys

base, head = sys.argv[1:]
def git(*args):
    return subprocess.check_output(("git", "-C", "source", *args), text=True).strip()

expected = {path: status for status, path in (line.split("\t") for line in git(
    "diff", "--no-renames", "--name-status", base, head,
).splitlines())}
actual = {}
for row in json.loads(Path("receipts/public-files.get.json").read_text()):
    path = row["filename"]
    assert path not in actual and row["sha"] == git("rev-parse", f"{head}:{path}"), row
    actual[path] = {"added": "A", "modified": "M"}[row["status"]]
assert len(actual) == 5 and actual == expected, (expected, actual)
print("All 5 changed blobs and statuses verified")
PY
git -C source diff --no-ext-diff --no-renames --binary --full-index "$base" "$head" > receipts/public.diff
cmp receipts/final.diff receipts/public.diff
jq -r '[.html_url,.created_at,.head.sha,.base.sha,.merge_commit_sha] | @tsv' receipts/public-pr.get.json

for attempt in {1..28}; do
    gh api --method GET "$repo/actions/runs" -f head_sha="$head" -f event=pull_request -f per_page=20 > receipts/public-runs.get.json
    mapfile -t ids < <(jq -r --arg h "$head" '.workflow_runs[] | select(
        .head_sha==$h and .event=="pull_request" and .run_attempt==1 and
        (.path==".github/workflows/compiler-ci.yml" or .path==".github/workflows/compiler-frontend-ci.yml" or .path==".github/workflows/compiler-early-ci.yml")) | .id' receipts/public-runs.get.json)
    jobs=0
    if [[ ${#ids[@]} -eq 3 ]]; then
        for id in "${ids[@]}"; do
            gh api "$repo/actions/runs/$id/jobs?per_page=100" > "receipts/public-jobs-$id.get.json"
            total=$(jq '.jobs | length' "receipts/public-jobs-$id.get.json")
            jobs=$((jobs + total))
        done
        if [[ $jobs -eq 10 ]]; then break; fi
    fi
    sleep 2
done
jq -r '.workflow_runs[] | [.id,.name,.status,.conclusion,.created_at,.head_sha,.html_url] | @tsv' receipts/public-runs.get.json
if compgen -G 'receipts/public-jobs-*.get.json' >/dev/null; then
    jq -r '.jobs[] | [.run_id,.id,.name,.status,.conclusion,.head_sha] | @tsv' receipts/public-jobs-*.get.json
fi
