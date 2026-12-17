#!/usr/bin/env bash
set -euo pipefail
out=/workspace/scratch/p2300
base=2f55d52a77a15412ea9254783a0d17c20560482f
base_tree=34f08858c1be3258941ff87b6ebe453b55ae77b8
initial=f3ce6175760c66e21f8a2fad495d7a92621506ca
head=f644a3091f61eb86aaf3b7a168ba25eb65d6d09d
tree=e89853007a9cd25586f6de2e9c5c7cbc0ce91176
ref=refs/heads/p2300-loop-range-facts
export GIT_TERMINAL_PROMPT=0
git_remote() {
    git -c credential.helper= -c 'credential.helper=!gh auth git-credential' "$@"
}
test "$(git remote get-url --push origin)" = https://github.com/wakairo/NewLang_Compiler.git
test "$(git rev-parse HEAD)" = "$head"
test "$(git rev-parse HEAD^{tree})" = "$tree"
test "$(git show -s --format=%P "$head")" = "$initial"
test "$(git show -s --format=%P "$initial")" = "$base"
test "$(git rev-parse "$base^{tree}")" = "$base_tree"
test -z "$(git status --porcelain)"
test "$(git diff --name-only "$base" "$head" | wc -l)" = 8
git diff --check "$base" "$head"
git diff --full-index --binary --no-ext-diff "$base" "$head" | cmp - "$out/candidate-full-index.diff"
sha256sum -c "$out/candidate-diff-hash.txt"
grep -Fxq '1549 passed, 1549 in final CTest inventory' "$out/final-ctest-audit.txt"
for step in final-format final-build final-ctest address-ctest undefined-ctest \
            final-native-gcc final-native-clang constant-exit-matrix fragment-repair-regression; do
    test "$(cat "$out/$step.status")" = 0
done
for check in rollback named-output; do
    test "$(cat "$out/final-fault/$check.status")" = 0
done
test ! -s "$out/frozen-production-siblings/repaired-production-delta.diff"
test -s "$out/internal-review.md"
test -s "$out/internal-review/probe.log"
test -s "$out/pre-push-api.json"
git_remote ls-remote origin refs/heads/main "$ref" > "$out/pre-push-refs.txt"
printf '%s\trefs/heads/main\n' "$base" | cmp - "$out/pre-push-refs.txt"
git_remote push origin "$head:$ref" > "$out/push.log" 2>&1
git_remote ls-remote origin refs/heads/main "$ref" > "$out/post-push-refs.txt"
printf '%s\trefs/heads/main\n%s\t%s\n' "$base" "$head" "$ref" | cmp - "$out/post-push-refs.txt"
cat "$out/push.log" "$out/post-push-refs.txt"
