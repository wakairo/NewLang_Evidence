#!/usr/bin/env bash
set -euo pipefail
umask 077
cd "$(dirname "$0")"
repo=wakairo/NewLang_Compiler
base=a1b7c55afcd6232f9d630ee051df6be8d72d2c08
branch=p2338-fixed-array-spans
mapfile -t pin < raw/local-pin.txt
new=${pin[0]}
tree=${pin[1]}
old=${pin[2]}
expected_paths=$(wc -l < raw/public-paths.txt)
remote=https://github.com/wakairo/NewLang_Compiler.git
remote_git() {
    git -c credential.helper= -c 'credential.helper=!gh auth git-credential' "$@"
}
test "$(git -C source remote get-url origin)" = "$remote"
test -z "$(git -C source status --porcelain)"
test "$(git -C source rev-parse HEAD)" = "$new"

confirmed=false
for attempt in {1..10}; do
    gh api "repos/$repo/pulls/2342" > raw/public-pr-get.json
    actual=$(jq -r .head.sha raw/public-pr-get.json)
    synthetic=$(jq -r .merge_commit_sha raw/public-pr-get.json)
    if [[ "$actual" == "$new" && "$synthetic" != null ]]; then
        gh api "repos/$repo/git/commits/$synthetic" > raw/synthetic-commit-get.json
        if jq -e --arg base "$base" --arg new "$new" --arg tree "$tree"             '.tree.sha==$tree and ([.parents[].sha]==[$base,$new])' raw/synthetic-commit-get.json >/dev/null; then
            confirmed=true
            break
        fi
    fi
    sleep 4
done
test "$confirmed" = true
gh api "repos/$repo/branches/main" > raw/public-main-get.json
gh api "repos/$repo/git/commits/$new" > raw/head-commit-get.json
jq -e --arg base "$base" '.protected and .commit.sha==$base' raw/public-main-get.json >/dev/null
jq -e --arg repo "$repo" --arg base "$base" --arg new "$new" --arg branch "$branch"     --argjson paths "$expected_paths"     '.number==2342 and .draft and .state=="open" and .changed_files==$paths and
     .head.sha==$new and .head.ref==$branch and .head.repo.full_name==$repo and
     .base.sha==$base and .base.ref=="main" and .base.repo.full_name==$repo' raw/public-pr-get.json >/dev/null
jq -e --arg sha "$new" --arg old "$old" --arg tree "$tree"     '.sha==$sha and .tree.sha==$tree and ([.parents[].sha]==[$old])' raw/head-commit-get.json >/dev/null
remote_git ls-remote "$remote" refs/heads/main "refs/heads/$branch" refs/pull/2342/head refs/pull/2342/merge > raw/public-refs.txt
for item in "$base refs/heads/main" "$new refs/heads/$branch" "$new refs/pull/2342/head" "$synthetic refs/pull/2342/merge"; do
    read -r sha ref <<< "$item"
    rg -Fx "$sha"$'\t'"$ref" raw/public-refs.txt >/dev/null
done
remote_git -C source fetch --no-tags "$remote" refs/pull/2342/head refs/pull/2342/merge > raw/public-fetch.log 2>&1
test "$(git -C source rev-parse "$synthetic^{tree}")" = "$tree"
git -C source diff --full-index --no-ext-diff --no-renames "$base" "$new" | cmp - raw/public-array.diff
git -C source diff --full-index --no-ext-diff --no-renames "$old" "$new" | cmp - raw/repair-only.diff
date -u +%FT%TZ > raw/public-verified-at.txt
cat raw/public-refs.txt raw/public-verified-at.txt
