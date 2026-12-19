#!/usr/bin/env bash
set -euo pipefail
umask 077
cd "$(dirname "$0")"
export GIT_TERMINAL_PROMPT=0
remote=https://github.com/wakairo/NewLang_Evidence.git
branch=archive/p2338-other-span-proof-20261219
member=p2338-other-span-proof
stage=evidence-stage
restore=evidence-restore
verify=/workspace/scratch/p2304/verify-evidence.py
remote_git() {
    git -c credential.helper= -c 'credential.helper=!gh auth git-credential' "$@"
}
test ! -e "$stage" && test ! -e "$restore"
remote_git ls-remote "$remote" "refs/heads/$branch" > evidence-branch-preflight.txt
test ! -s evidence-branch-preflight.txt
jq -e '.number==2342 and .draft and .head.sha=="56d89e2699a485b4d5df25ca605cd8812b9dbfde" and .base.sha=="a1b7c55afcd6232f9d630ee051df6be8d72d2c08"' raw/public-pr-body-get.json >/dev/null
jq -e 'length==10 and all(.head_sha=="56d89e2699a485b4d5df25ca605cd8812b9dbfde")' raw/public-jobs-summary.json >/dev/null
test -z "$(git -C source status --porcelain)"
mkdir -p "$stage/$member"
cp -R -- first raw "$stage/$member/"
cp -- baseline.py archive-final.sh "$verify" "$stage/$member/"
cat > "$stage/$member/README.md" <<'MD'
# Track P #2338 fixed sibling span proof

This is P's own evidence for C repair 7862765928 and clarification
7862801456. The source and tests are published in NewLang_Compiler Draft
#2342. The exact public identity, 62-path main diff and 7-path repair diff
are in raw/public-pr-body-get.json, raw/public-commit-after-push.json,
raw/final-main-full-index.diff and raw/final-repair-full-index.diff.

first/ contains the fixed P-authored sources and perturbation corpus.
raw/original* and raw/short-original preserve the old first results, P7
diagnosis and output-preservation checks. The independently private R
original and oracle are absent. raw/final-normal-ctest.log records 8/8,
raw/final-focused-ctest.log records 10/10 selected existing tests,
raw/final-address-ctest.log and raw/final-undefined-ctest.log record
3/3 each. The longer initial ASan fault run was interrupted and is
retained in raw/address-ctest.log and its disposition; final fault tests
use the smaller source, including OOM and no-clobber sweeps.

All ten natural PR jobs had started at the recorded handoff snapshot.
The full Required run is delegated to CI. The prior repair's evidence
was independently restored from NewLang_Evidence commit
d6cd4120ab1d1b3ba9357af88bb3277a6b161222. Run
`python3 -B verify-evidence.py check .` in this restored directory.
MD
python3 -B "$verify" create "$stage/$member" > evidence-manifest.txt
git -C "$stage" init -q -b "$branch"
git -C "$stage" add -- "$member"
git -C "$stage" -c user.name='Track P' -c user.email=track-p@users.noreply.github.com commit -qm 'Archive #2338 sibling span proof and public handoff'
commit=$(git -C "$stage" rev-parse HEAD)
tree=$(git -C "$stage" rev-parse 'HEAD^{tree}')
printf '%s %s\n' "$commit" "$tree" > evidence-pin.txt
remote_git -C "$stage" push --no-follow-tags "$remote" "$commit:refs/heads/$branch" > evidence-push.log 2>&1
remote_git ls-remote "$remote" "refs/heads/$branch" > evidence-ref.txt
printf '%s\trefs/heads/%s\n' "$commit" "$branch" | cmp - evidence-ref.txt
remote_git clone --depth=1 --single-branch --no-tags --no-local --branch "$branch" "$remote" "$restore" > evidence-restore.log 2>&1
test "$(git -C "$restore" rev-parse HEAD)" = "$commit"
test "$(git -C "$restore" rev-parse 'HEAD^{tree}')" = "$tree"
test ! -e "$restore/.git/objects/info/alternates"
python3 -B "$verify" check "$restore/$member" > evidence-restore-verified.txt
cmp evidence-manifest.txt evidence-restore-verified.txt
for file in final-main-full-index.diff final-repair-full-index.diff public-pr-body-get.json public-jobs-summary.json final-normal-ctest.log final-address-ctest.log final-undefined-ctest.log final-focused-ctest.log; do
    cmp "raw/$file" "$restore/$member/raw/$file"
done
cmp first/06_other_length_and_literal.nl "$restore/$member/first/06_other_length_and_literal.nl"
date -u +%FT%TZ > evidence-verified-at.txt
cat evidence-pin.txt evidence-restore-verified.txt evidence-verified-at.txt
