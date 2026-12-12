#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
repo=wakairo/NewLang_Evidence
remote="https://github.com/$repo.git"
branch=p2212-trial15-evidence
prior=33b922daec902fa057be8c8521834a5be72f7a95
original=trial15/p2212-scoped-writer-helper-result
preceding=trial15/p2212-repair-discard
relative=trial15/p2212-provenance-repair
stage="$(cat archive-stage-path.txt)"
case "$stage" in /tmp/p2212-provenance-stage.????????) ;; *) exit 1 ;; esac
test -s authority/r-release-checkpoint.json
test "$(git -C "$stage" remote get-url origin)" = "$remote"
test "$(git -C "$stage" symbolic-ref --short HEAD)" = "$branch"
test "$(git -C "$stage" rev-parse HEAD)" = "$prior"
test "$(git ls-remote "$remote" "refs/heads/$branch" | cut -f1)" = "$prior"
jq -e '.normal.passed == 1500 and .address_leak.passed == 17 and
       .undefined.passed == 17 and .repair_paths == 2' final/qualification.json >/dev/null
cohort="$stage/$relative"
mkdir -p "$cohort"
cp -a authority first final qualify.py prepare-normal.py archive.sh "$cohort/"
python3 final/manifest.py write "$cohort" | tee archive-manifest.txt
git -C "$stage" add -f -- "$relative"
git -C "$stage" diff --cached --name-only | awk -v root="$relative/" 'index($0,root) != 1 {exit 1}'
git -C "$stage" commit -qm 'Archive P6 Trial 15 provenance repair evidence'
commit="$(git -C "$stage" rev-parse HEAD)"
tree="$(git -C "$stage" rev-parse 'HEAD^{tree}')"
test "$(git -C "$stage" show -s --format=%P HEAD)" = "$prior"
test -z "$(git -C "$stage" status --porcelain=v1)"
printf '%s\n%s\n' "$commit" "$tree" > archive-planned-id.txt
start="$(date -u +%s)"
git -C "$stage" push origin "$commit:refs/heads/$branch" 2>&1 | tee archive-push.log
gh api "repos/$repo/git/ref/heads/$branch" > archive-ref.json
gh api "repos/$repo/git/commits/$commit" > archive-commit.json
jq -e --arg head "$commit" '.object.sha == $head' archive-ref.json >/dev/null
jq -e --arg tree "$tree" --arg prior "$prior"   '.tree.sha == $tree and [.parents[].sha] == [$prior]' archive-commit.json >/dev/null
restore="$(mktemp -d /tmp/p2212-provenance-restore.XXXXXXXX)"
printf '%s\n' "$restore" > archive-restore-path.txt
git clone --depth=1 --single-branch --no-tags --no-local --branch "$branch" "$remote" "$restore" > archive-restore.log 2>&1
test ! -e "$restore/.git/objects/info/alternates"
test "$(git -C "$restore" rev-parse HEAD)" = "$commit"
test "$(git -C "$restore" rev-parse 'HEAD^{tree}')" = "$tree"
cmp "$cohort/manifest.json" "$restore/$relative/manifest.json"
python3 final/manifest.py verify "$restore/$relative" | tee archive-restored.txt
cmp archive-manifest.txt archive-restored.txt
python3 final/manifest.py verify "$restore/$original" > archive-original-restored.txt
cmp authority/original-archive-recheck.txt archive-original-restored.txt
python3 final/manifest.py verify "$restore/$preceding" > archive-preceding-restored.txt
cmp authority/previous-archive-recheck.txt archive-preceding-restored.txt
{
  printf '%s\n' "owner=P6" "ref=refs/heads/$branch" "commit=$commit" "tree=$tree" "parent=$prior"     "source=$(sed -n '1p' final/candidate.identity)" "elapsed_seconds=$(($(date -u +%s)-start))"     "url=https://github.com/$repo/tree/$commit/$relative"
  cat archive-restored.txt
} | tee archive-verified.txt
