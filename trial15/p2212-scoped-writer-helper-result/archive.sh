#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
root="$PWD"
repo=wakairo/NewLang_Evidence
remote="https://github.com/$repo.git"
branch=p2212-trial15-evidence
rel=trial15/p2212-scoped-writer-helper-result
stage="$(cat archive-stage-path.txt)"
parent="$(jq -r .object.sha authority/evidence-base-ref.json)"
candidate="$(sed -n '1p' final/candidate.identity)"
case "$stage" in /tmp/p2212-evidence-stage.????????) ;; *) exit 1 ;; esac
test "$(git -C "$stage" remote get-url origin)" = "$remote"
test "$(git -C "$stage" symbolic-ref --short HEAD)" = "$branch"
test "$(git -C "$stage" rev-parse HEAD)" = "$parent"
test -z "$(git ls-remote "$remote" "refs/heads/$branch")"
jq -e --arg head "$candidate"   '.head == $head and .frontend_full.passed == 1500 and
   .address_leak.passed == 17 and .undefined.passed == 17' final/qualification.json >/dev/null
cohort="$stage/$rel"
mkdir -p "$cohort"
cp -a authority first final qualify.py archive.sh "$cohort/"
python3 final/manifest.py write "$cohort" | tee archive-manifest.txt
git -C "$stage" add -f -- "$rel"
git -C "$stage" diff --cached --name-only | awk -v root="$rel/" 'index($0,root) != 1 {exit 1}'
git -C "$stage" commit -qm 'Archive P6 Trial 15 scoped writer helper evidence'
commit="$(git -C "$stage" rev-parse HEAD)"
tree="$(git -C "$stage" rev-parse 'HEAD^{tree}')"
test "$(git -C "$stage" show -s --format=%P HEAD)" = "$parent"
test -z "$(git -C "$stage" status --porcelain=v1)"
printf '%s\n%s\n' "$commit" "$tree" > archive-planned-id.txt
started="$(date -u +%s)"
git -C "$stage" push origin "$commit:refs/heads/$branch" 2>&1 | tee archive-push.log
gh api "repos/$repo/git/ref/heads/$branch" > archive-ref.json
gh api "repos/$repo/git/commits/$commit" > archive-commit.json
jq -e --arg commit "$commit" '.object.sha == $commit' archive-ref.json >/dev/null
jq -e --arg tree "$tree" --arg parent "$parent"   '.tree.sha == $tree and [.parents[].sha] == [$parent]' archive-commit.json >/dev/null
restore="$(mktemp -d /tmp/p2212-evidence-restore.XXXXXXXX)"
printf '%s\n' "$restore" > archive-restore-path.txt
git clone --depth=1 --single-branch --no-tags --no-local --branch "$branch" "$remote" "$restore"   > archive-restore.log 2>&1
test ! -e "$restore/.git/objects/info/alternates"
test "$(git -C "$restore" rev-parse HEAD)" = "$commit"
test "$(git -C "$restore" rev-parse 'HEAD^{tree}')" = "$tree"
cmp "$cohort/manifest.json" "$restore/$rel/manifest.json"
python3 final/manifest.py verify "$restore/$rel" | tee archive-restored.txt
cmp archive-manifest.txt archive-restored.txt
{
  printf '%s\n' "owner=P6" "ref=refs/heads/$branch" "commit=$commit" "tree=$tree"     "parent=$parent" "source=$candidate" "elapsed_seconds=$(($(date -u +%s)-started))"     "url=https://github.com/$repo/tree/$commit/$rel"
  cat archive-restored.txt
} | tee archive-verified.txt
