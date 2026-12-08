#!/usr/bin/env bash
set -euo pipefail
pr=$1
base=$2
head=$3
tree=$4
parent=$5
branch=p2175-ordinary-if-edge-check
repo=wakairo/NewLang_Compiler
out=receipts/public
mkdir -p "$out"
gh api "repos/$repo/pulls/$pr" > "$out/pr.get.json"
gh api "repos/$repo/git/ref/heads/main" > "$out/main.get.json"
gh api "repos/$repo/git/ref/heads/$branch" > "$out/ref.get.json"
gh api "repos/$repo/git/commits/$head" > "$out/commit.get.json"
gh api --paginate "repos/$repo/pulls/$pr/files?per_page=100" | jq -s 'add' > "$out/files.get.json"
git -C source ls-remote origin refs/heads/main "refs/heads/$branch" \
    "refs/pull/$pr/head" "refs/pull/$pr/merge" > "$out/refs.git"
jq -e --arg h "$head" --arg b "$base" --arg r "$branch" --arg repo "$repo" \
    '.draft and .state == "open" and .head.sha == $h and .head.ref == $r and
     .base.sha == $b and .base.ref == "main" and .head.repo.full_name == $repo
     and .base.repo.full_name == $repo' "$out/pr.get.json" >/dev/null
jq -e --arg h "$head" '.object.sha == $h' "$out/ref.get.json" >/dev/null
jq -e --arg b "$base" '.object.sha == $b' "$out/main.get.json" >/dev/null
jq -e --arg h "$head" --arg p "$parent" --arg t "$tree" \
    '.sha == $h and .tree.sha == $t and [.parents[].sha] == [$p]' \
    "$out/commit.get.json" >/dev/null
rg -q "^$head[[:space:]]+refs/pull/$pr/head$" "$out/refs.git"
jq -r '.[] | [.filename, .sha, .status] | @tsv' "$out/files.get.json" |
    LC_ALL=C sort > "$out/public-path-blob.txt"
expected="$out/local-path-blob.txt"
git -C source diff --no-renames --name-status "$base" "$head" |
    while IFS=$'\t' read -r status path; do
        case "$status" in A) kind=added ;; M) kind=modified ;; *) exit 1 ;; esac
        printf '%s\t%s\t%s\n' "$path" "$(git -C source rev-parse "$head:$path")" "$kind"
    done | LC_ALL=C sort > "$expected"
cmp "$expected" "$out/public-path-blob.txt"
git -C source diff --full-index --binary --no-ext-diff "$base" "$head" > "$out/diff"
cmp raw/qualification-repaired/full-index.diff "$out/diff"
sha256sum "$out/diff" > "$out/diff.sha256"

synthetic=$(awk -v ref="refs/pull/$pr/merge" '$2 == ref {print $1}' "$out/refs.git")
test -n "$synthetic"
gh api "repos/$repo/git/commits/$synthetic" > "$out/synthetic.get.json"
jq -e --arg h "$head" --arg b "$base" --arg t "$tree" \
    '.tree.sha == $t and [.parents[].sha] == [$b, $h]' \
    "$out/synthetic.get.json" >/dev/null
printf '%s\n' "$synthetic" > "$out/synthetic.sha"

gh api --method GET "repos/$repo/actions/runs" -f event=pull_request -f branch="$branch" \
    -f head_sha="$head" -F per_page=30 > "$out/runs.get.json"
jq -r --argjson pr "$pr" --arg h "$head" \
    '.workflow_runs[] | select(.head_sha == $h and .event == "pull_request" and .run_attempt == 1 and any(.pull_requests[]?; .number == $pr))
     | [.id, .name, .status, .conclusion // "-", .html_url] | @tsv' \
    "$out/runs.get.json" > "$out/runs.tsv"
while IFS=$'\t' read -r id _; do
    gh api --method GET "repos/$repo/actions/runs/$id/jobs" -F per_page=100 > "$out/jobs-$id.get.json"
done < "$out/runs.tsv"
test -s "$out/runs.tsv"
jq -r '.jobs[] | [.run_id, .id, .name, .status, .conclusion // "-", .html_url] | @tsv' \
    "$out"/jobs-*.get.json > "$out/jobs.tsv"
cat "$out/runs.tsv" "$out/jobs.tsv"
