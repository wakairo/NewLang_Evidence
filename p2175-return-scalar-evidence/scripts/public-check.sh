#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "$0")"
repo=https://github.com/wakairo/NewLang_Compiler.git
ref=refs/heads/p2175-ordinary-if-edge-check
head=51441b5f079e03ca416241c0f9b9ad171695419b
tree=0cfc15969f3c491e1002772e8f320ce5102321c0
parent=47c6bcca6602a079ff34966389b02ed26d16be14
base=6d0e2d7fbe4780fad1889c5fc38d2f9204467dea
raw="raw/${head:0:7}"
action="$1"

test "$(git -C source rev-parse HEAD)" = "$head"
test "$(git -C source rev-parse HEAD^{tree})" = "$tree"
test "$(git -C source show -s --format=%P HEAD)" = "$parent"
test -z "$(git -C source status --porcelain)"
git -C source merge-base --is-ancestor "$base" "$head"
git -C source diff --check "$parent" "$head"
git -C source diff --binary --full-index "$parent" "$head" | cmp - "$raw/update.diff"
git -C source diff --binary --full-index "$base" "$head" | cmp - "$raw/base.diff"
test "$(sha256sum "$raw/update.diff" | cut -d' ' -f1)" = 40a40ca8a2b6cfc9e4c3dd53c200040b7d2de4cbc9bc38670d08ba0c07c9c78c
test "$(sha256sum "$raw/base.diff" | cut -d' ' -f1)" = 2be08d0cfd385990410e5ea7600fc6001ab4066c9b44b52256a7ebaa82b15d51

if [[ "$action" == publish ]]; then
    for receipt in release-build release-ctest reference sanitizer-build sanitizer-tail-sweeps release-tail-sweeps; do
        test "$(cat "$raw/$receipt.status")" = 0
    done
    for execution in "$raw/release-execution.json" "$raw/"{address,undefined}/execution.json; do
        jq -e '.selected == .observed and
               (.failed + .skipped + .missing + .unexpected | length) == 0 and
               .duplicates == 0' "$execution" >/dev/null
    done
    git ls-remote "$repo" refs/heads/main "$ref" refs/pull/2176/head refs/pull/2176/merge \
        > "$raw/pre-push-refs.git"
    test "$(awk '$2=="refs/heads/main" {print $1}' "$raw/pre-push-refs.git")" = "$base"
    test "$(awk -v ref="$ref" '$2==ref {print $1}' "$raw/pre-push-refs.git")" = "$parent"
    test "$(awk '$2=="refs/pull/2176/head" {print $1}' "$raw/pre-push-refs.git")" = "$parent"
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
git -C source show -s --format='%H %T %P' "$head" "$synthetic" "$base" > "$raw/public-pins.git"
cat "$raw/public-pins.git"
