#!/usr/bin/env bash
set -euo pipefail
out=/workspace/scratch/p2300
stage="$out/evidence-stage"
restore="$out/evidence-restore"
member=p2300-loop-range-facts
branch=archive/p2300-loop-range-facts-20261217
url=https://github.com/wakairo/NewLang_Evidence.git
export GIT_TERMINAL_PROMPT=0
git_remote() {
    git -c credential.helper= -c 'credential.helper=!gh auth git-credential' "$@"
}
test ! -e "$stage"
test ! -e "$restore"
git_remote ls-remote "$url" HEAD "refs/heads/$branch" > "$out/archive-before-write.txt"
test "$(wc -l < "$out/archive-before-write.txt")" -eq 1
rg -q '^[0-9a-f]{40}[[:space:]]+HEAD$' "$out/archive-before-write.txt"
test -s "$out/public-pin.json"
test -s "$out/public-ci.json"
df -B1 /workspace > "$out/archive-disk-before.txt"
df -Pi /workspace >> "$out/archive-disk-before.txt"
mkdir "$stage"
python3 -B "$out/archive-stage.py" "$out" "$stage/$member" > "$out/archive-stage-verified.txt"
python3 -B "$out/verify-evidence.py" create "$stage/$member" > "$out/archive-manifest.txt"
name=$(git show -s --format=%an HEAD)
email=$(git show -s --format=%ae HEAD)
git -C "$stage" init -q -b "$branch"
git -C "$stage" add -- "$member"
git -C "$stage" -c "user.name=$name" -c "user.email=$email" commit -q \
    -m 'Preserve Track P 2300 loop interval query evidence'
head=$(git -C "$stage" rev-parse HEAD)
tree=$(git -C "$stage" rev-parse HEAD^{tree})
printf '%s %s\n' "$head" "$tree" > "$out/archive-pin.txt"
git_remote -C "$stage" push "$url" "$head:refs/heads/$branch" > "$out/archive-push.log" 2>&1
git_remote ls-remote "$url" "refs/heads/$branch" > "$out/archive-remote.txt"
printf '%s\trefs/heads/%s\n' "$head" "$branch" | cmp - "$out/archive-remote.txt"
start=$(date +%s)
git_remote clone --depth=1 --single-branch --no-tags --no-local --branch "$branch" \
    "$url" "$restore" > "$out/archive-restore.log" 2>&1
test "$(git -C "$restore" rev-parse HEAD)" = "$head"
test "$(git -C "$restore" rev-parse HEAD^{tree})" = "$tree"
test ! -e "$restore/.git/objects/info/alternates"
test "$(git -C "$restore" rev-parse --is-shallow-repository)" = true
test "$(git -C "$restore" ls-tree --name-only HEAD)" = "$member"
test -z "$(git -C "$restore" status --porcelain --untracked-files=all)"
python3 -B "$out/verify-evidence.py" check "$restore/$member" > "$out/archive-restore-verified.txt"
cmp "$out/archive-manifest.txt" "$out/archive-restore-verified.txt"
checked="$restore/$member"
source="$checked/first/division-direct.pank"
test "$(sha256sum "$source" | cut -d' ' -f1)" = a1ca5f2c346ce8f13b2f1b039533adb407e2e990e738fccaa4204ed7c1d6daa2
original="$checked/comparisons/adopted/division-direct"
test "$(cat "$original/check.status")" = 3
test "$(cat "$original/default.status")" = 3
test ! -s "$original/default.stdout"
rg -q USIZE-DIVISION-NONZERO "$original/check.stderr"
cmp "$source" "$checked/final-native-gcc/division-only/source.pank"
test "$(cat "$checked/final-ctest.status")" = 0
cmp "$out/public-pin.json" "$checked/public-pin.json"
cmp "$out/public-ci.json" "$checked/public-ci.json"
{
    printf 'Fresh clone and full comparison %s seconds\n' "$(( $(date +%s) - start ))"
    printf 'FIRST source, original CHECK and C17 denial, final exact evidence and CI receipts verified\n'
} > "$out/archive-FIRST-verified.txt"
cat "$out/archive-pin.txt" "$out/archive-restore-verified.txt" "$out/archive-FIRST-verified.txt"
