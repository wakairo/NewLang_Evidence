#!/usr/bin/env bash
set -euo pipefail
out=/workspace/scratch/p2297-candidate-chain
stage="$out/evidence-stage"
restore="$out/evidence-restore"
member=p2297-candidate-chain
branch=archive/p2297-candidate-chain-20261216
url=https://github.com/wakairo/NewLang_Evidence.git
export GIT_TERMINAL_PROMPT=0
git_remote() {
    git -c credential.helper= -c 'credential.helper=!gh auth git-credential' "$@"
}
test ! -e "$stage"
test ! -e "$restore"
mkdir "$stage"
git_remote ls-remote "$url" HEAD "refs/heads/$branch" > "$out/archive-before-write.txt"
test "$(wc -l < "$out/archive-before-write.txt")" -eq 1
grep -qE '^[0-9a-f]{40}[[:space:]]+HEAD$' "$out/archive-before-write.txt"
df -B1 /workspace > "$out/archive-disk-before.txt"
df -i /workspace >> "$out/archive-disk-before.txt"
python3 -B "$out/archive-stage.py" "$out" "$stage/$member" > "$out/archive-stage-verified.txt"
python3 -B "$out/verify-evidence.py" create "$stage/$member" > "$out/archive-manifest.txt"
(
    name="$(git show -s --format=%an HEAD)"
    email="$(git show -s --format=%ae HEAD)"
    git -C "$stage" init -q -b "$branch"
    git -C "$stage" -c "user.name=$name" -c "user.email=$email" add -- "$member"
    git -C "$stage" -c "user.name=$name" -c "user.email=$email" commit -q \
        -m "Preserve Track P 2297 loop exit candidate repair evidence"
)
head="$(git -C "$stage" rev-parse HEAD)"
tree="$(git -C "$stage" rev-parse HEAD^{tree})"
printf '%s %s\n' "$head" "$tree" > "$out/archive-pin.txt"
git_remote -C "$stage" push "$url" "$head:refs/heads/$branch" > "$out/archive-push.log" 2>&1
git_remote ls-remote "$url" "refs/heads/$branch" > "$out/archive-remote.txt"
printf '%s\trefs/heads/%s\n' "$head" "$branch" | cmp - "$out/archive-remote.txt"
start="$(date +%s)"
git_remote clone --depth=1 --single-branch --no-tags --no-local --branch "$branch" \
    "$url" "$restore" > "$out/archive-restore.log" 2>&1
test "$(git -C "$restore" rev-parse HEAD)" = "$head"
test "$(git -C "$restore" rev-parse HEAD^{tree})" = "$tree"
test ! -e "$restore/.git/objects/info/alternates"
printf 'shallow=%s\n' "$(git -C "$restore" rev-parse --is-shallow-repository)" >> "$out/archive-restore.log"
test "$(git -C "$restore" ls-tree --name-only HEAD)" = "$member"
test -z "$(git -C "$restore" status --porcelain --untracked-files=all)"
python3 -B "$out/verify-evidence.py" check "$restore/$member" > "$out/archive-restore-verified.txt"
cmp "$out/archive-manifest.txt" "$out/archive-restore-verified.txt"
source="$restore/$member/cases/c-required-single-carry.pank"
test "$(sha256sum "$source" | cut -d' ' -f1)" = 2606dfe7ec60eda76830e092b8c5a1e18c3d28154c392bff0960fac40994a418
test "$(cat "$restore/$member/comparisons/old/c-required-single-carry/check.status")" = 3
test "$(cat "$restore/$member/comparisons/old/c-required-single-carry/default.status")" = 3
test ! -s "$restore/$member/comparisons/old/c-required-single-carry/default.stdout"
cmp "$source" "$restore/$member/final-native-gcc/single-carry-candidates/source.pank"
{
    printf 'archive restore and complete comparison %s seconds\n' "$(( $(date +%s) - start ))"
    printf 'FIRST source and original CHECK/C17 RED verified\n'
} > "$out/archive-FIRST-verified.txt"
cat "$out/archive-pin.txt" "$out/archive-restore-verified.txt" "$out/archive-FIRST-verified.txt"
