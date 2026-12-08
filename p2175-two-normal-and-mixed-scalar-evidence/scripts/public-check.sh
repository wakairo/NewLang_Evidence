#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "$0")"
repo=https://github.com/wakairo/NewLang_Compiler.git
ref=refs/heads/p2175-ordinary-if-edge-check
head=cdb458e70a6ceb41c99a9aa06520246df4a3fca5
tree=3870b6f158e6326a4b264b6a207266134029bb7a
parent=f4525259e594668ef1008b19454b86116fc94290
old=51441b5f079e03ca416241c0f9b9ad171695419b
base=6d0e2d7fbe4780fad1889c5fc38d2f9204467dea
raw="raw/${head:0:7}"
action="$1"

test "$(git -C source rev-parse HEAD)" = "$head"
test "$(git -C source rev-parse HEAD^{tree})" = "$tree"
test "$(git -C source show -s --format=%P HEAD)" = "$parent"
test "$(git -C source show -s --format=%P "$parent")" = "$old"
test -z "$(git -C source status --porcelain)"
git -C source merge-base --is-ancestor "$base" "$head"
git -C source diff --check "$old" "$head"
git -C source diff --exit-code "$old" "$head" -- tests/r-trial8-check-if
git -C source diff --binary --full-index "$parent" "$head" | cmp - "$raw/second.diff"
git -C source diff --binary --full-index "$old" "$head" | cmp - "$raw/update.diff"
git -C source diff --binary --full-index "$base" "$head" | cmp - "$raw/base.diff"
test "$(sha256sum "$raw/second.diff" | cut -d' ' -f1)" = 0673f7a99bd63ff5b779736099c0a5f58c1ccd6b6cde30a919ed6dba9e8af7b5
test "$(sha256sum "$raw/update.diff" | cut -d' ' -f1)" = 74a679863fa0a13e29f49ee6649970b5a2b3398081c8388db5c8d92949f93c0e
test "$(sha256sum "$raw/base.diff" | cut -d' ' -f1)" = a9581dc9e340b809b1254a531cda17408e4a7e469fdd0b5fb9a63ae8679c2f77

if [[ "$action" == publish ]]; then
    test -s "$raw/qualification.md"
    test -s "$raw/qualification-finished.txt"
    git ls-remote "$repo" refs/heads/main "$ref" refs/pull/2176/head refs/pull/2176/merge \
        > "$raw/pre-push-refs.git"
    test "$(awk '$2=="refs/heads/main" {print $1}' "$raw/pre-push-refs.git")" = "$base"
    test "$(awk -v ref="$ref" '$2==ref {print $1}' "$raw/pre-push-refs.git")" = "$old"
    test "$(awk '$2=="refs/pull/2176/head" {print $1}' "$raw/pre-push-refs.git")" = "$old"
    test ! -e "$raw/public-push.status"
    date -u +%FT%TZ > "$raw/public-push-started.txt"
    status=0
    git -C source push --porcelain "$repo" "$head:$ref" > "$raw/public-push.log" 2>&1 || status=$?
    printf '%s\n' "$status" > "$raw/public-push.status"
    date -u +%FT%TZ > "$raw/public-push-finished.txt"
    exit "$status"
fi

test "$action" = verify
git ls-remote "$repo" refs/heads/main "$ref" refs/pull/2176/head refs/pull/2176/merge \
    > "$raw/public-refs.git"
test "$(awk '$2=="refs/heads/main" {print $1}' "$raw/public-refs.git")" = "$base"
test "$(awk -v ref="$ref" '$2==ref {print $1}' "$raw/public-refs.git")" = "$head"
test "$(awk '$2=="refs/pull/2176/head" {print $1}' "$raw/public-refs.git")" = "$head"
synthetic=$(awk '$2=="refs/pull/2176/merge" {print $1}' "$raw/public-refs.git")
test -n "$synthetic"
git -C source fetch --no-tags "$repo" refs/pull/2176/head refs/pull/2176/merge \
    > "$raw/public-fetch.log" 2>&1
test "$(git -C source show -s --format=%P "$synthetic")" = "$base $head"
test "$(git -C source rev-parse "$synthetic^{tree}")" = "$tree"
git -C source diff --binary --full-index "$base" "$synthetic" | cmp - "$raw/base.diff"
git -C source show -s --format='%H %T %P' "$head" "$parent" "$synthetic" "$base" > "$raw/public-pins.git"
cat "$raw/public-pins.git"
