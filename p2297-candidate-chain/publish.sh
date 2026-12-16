#!/usr/bin/env bash
set -euo pipefail
out=/workspace/scratch/p2297-candidate-chain
base=c6ff814902310d1c22f786c1105f7122059e8738
old=ee596c6886d90ae1f7b337517bd1441cd26e0723
head=9a0afd3fa32a5eb75a23fdeed4d87fe8c27de1a2
tree=34f08858c1be3258941ff87b6ebe453b55ae77b8
ref=refs/heads/p2297-loop-header-facts
pr_head=refs/pull/2298/head
credential='!gh auth git-credential'
export GIT_TERMINAL_PROMPT=0
git_remote() {
    git -c credential.helper= -c "credential.helper=$credential" "$@"
}
assert_ref() {
    printf '%s\t%s\n' "$1" "$2" | grep -Fqx -f - "$3"
}
test "$(git rev-parse HEAD)" = "$head"
test "$(git rev-parse HEAD^{tree})" = "$tree"
test "$(git rev-parse HEAD^)" = "$old"
test -z "$(git status --porcelain)"
git merge-base --is-ancestor "$base" "$head"
git diff --check "$old" "$head"
git diff --no-ext-diff --binary --full-index "$old" "$head" | cmp - "$out/repair-full-index.diff"
git diff --no-ext-diff --binary --full-index "$base" "$head" | cmp - "$out/pr-full-index.diff"
for label in final-format final-build final-ctest address-ctest undefined-ctest final-native-gcc final-native-clang; do
    test "$(cat "$out/$label.status")" = 0
done
for record in constant-matrix/observations.status compile-cost/observations.status baseline-native/observations.status fragment-probe/observations.status final-fault/rollback.status final-fault/named.status; do
    test "$(cat "$out/$record")" = 0
done
git_remote ls-remote origin refs/heads/main "$ref" "$pr_head" refs/pull/2298/merge > "$out/pre-push-refs.txt"
assert_ref "$base" refs/heads/main "$out/pre-push-refs.txt"
assert_ref "$old" "$ref" "$out/pre-push-refs.txt"
assert_ref "$old" "$pr_head" "$out/pre-push-refs.txt"
git_remote push origin "$head:$ref" > "$out/push.log" 2>&1
git_remote ls-remote origin refs/heads/main "$ref" "$pr_head" refs/pull/2298/merge > "$out/post-push-refs.txt"
assert_ref "$base" refs/heads/main "$out/post-push-refs.txt"
assert_ref "$head" "$ref" "$out/post-push-refs.txt"
cat "$out/push.log" "$out/post-push-refs.txt"
