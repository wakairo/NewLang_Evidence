#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
evidence=wakairo/NewLang_Evidence
remote="https://github.com/$evidence.git"
parent=95925ed467cb72a2daf6b6a98a9f72293ad224f2
ref=p2227-trial18-rework-evidence
relative=trial18/p2227-rework
stage=$(cat rework/evidence-stage.txt)
test -d "$stage/$relative"
test "$(git -C "$stage" rev-parse HEAD)" = "$parent"
test -z "$(git ls-remote "$remote" "refs/heads/$ref")"
test -s rework/qualified/qualification.json
cohort="$stage/$relative"
cp -a rework/{qualified,prototype-d7f7f7aa,held-ci-later,held-ci-complete,qualification.py,manifest.py,archive.sh,normal.sh,replay-final.sh} "$cohort/"
cp rework/sanitizer.sh "$cohort/"
cp rework/evidence-notes.md "$cohort/README.md"
python3 rework/manifest.py write "$cohort" |tee rework/evidence-manifest.txt
git -C "$stage" add -f -- "$relative"
test -z "$(git -C "$stage" diff --cached --name-only |rg -v "^$relative/" || true)"
git -C "$stage" -c user.name='Codex P6' -c user.email=codex@users.noreply.github.com commit -qm 'Archive Trial 18 rework first results and qualification'
commit=$(git -C "$stage" rev-parse HEAD)
tree=$(git -C "$stage" rev-parse HEAD^{tree})
test "$(git -C "$stage" show -s --format=%P HEAD)" = "$parent"
git -C "$stage" push origin "$commit:refs/heads/$ref" >rework/evidence-push.log 2>&1
gh api "repos/$evidence/git/ref/heads/$ref" >rework/evidence-ref.json
gh api "repos/$evidence/git/commits/$commit" >rework/evidence-commit.json
jq -e --arg commit "$commit" '.object.sha == $commit' rework/evidence-ref.json >/dev/null
jq -e --arg tree "$tree" --arg parent "$parent" '.tree.sha == $tree and [.parents[].sha] == [$parent]' rework/evidence-commit.json >/dev/null
restore=$(mktemp -d /tmp/p2227-rework-restore.XXXXXXXX)
printf '%s\n' "$restore" >rework/evidence-restore-path.txt
git clone -q --depth=1 --no-local --single-branch --no-tags --branch "$ref" "$remote" "$restore"
test ! -e "$restore/.git/objects/info/alternates"
test "$(git -C "$restore" show -s --format='%H %T %P' HEAD)" = "$commit $tree $parent"
python3 rework/manifest.py verify "$restore/$relative" >rework/evidence-restored.txt
cmp rework/evidence-manifest.txt rework/evidence-restored.txt
python3 manifest.py verify "$restore/trial18/p2227-route7" >rework/evidence-original-restored.txt
{
  printf '%s\n' "ref=refs/heads/$ref" "commit=$commit" "tree=$tree" "parent=$parent" "url=https://github.com/$evidence/tree/$commit/$relative"
  cat rework/evidence-restored.txt
  printf 'original %s\n' "$(cat rework/evidence-original-restored.txt)"
} |tee rework/evidence-verified.txt
