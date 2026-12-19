#!/usr/bin/env bash
set -euo pipefail
umask 077
cd "$(dirname "$0")"
export GIT_TERMINAL_PROMPT=0
remote=https://github.com/wakairo/NewLang_Evidence.git
branch=archive/p2338-same-span-call-20261219
member=p2338-same-span-call
stage=evidence-stage
restore=evidence-restore
verify=/workspace/scratch/p2304/verify-evidence.py
remote_git() {
    git -c credential.helper= -c 'credential.helper=!gh auth git-credential' "$@"
}

test ! -e "$stage" && test ! -e "$restore"
remote_git ls-remote "$remote" "refs/heads/$branch" > evidence-branch-preflight.txt
test ! -s evidence-branch-preflight.txt
head=$(awk '{print $1}' raw/local-pin.txt)
jq -e --arg head "$head" '.number==2342 and .draft and .head.sha==$head' raw/public-pr-get.json >/dev/null
jq -e --arg head "$head" 'length==10 and all(.head_sha==$head)' raw/public-jobs-summary.json >/dev/null
test -z "$(git -C source status --porcelain)"

mkdir -p "$stage/$member"
cp -R -- first raw "$stage/$member/"
cp -- freeze-first.py measure-first.py verify-fixed.py archive-final.sh "$verify" "$stage/$member/"
cat > "$stage/$member/README.md" <<'MD'
# Track P #2338 same span write or skip and copied extent OOM

This archive records P's controls for C request 7863323911. It contains
P-authored inputs and public coordination material. R's private inputs and
oracle remain with R. The preceding archive was restored and verified at
NewLang_Evidence commit 20a4e7687a48b5f84d64e2ecb921eb3dc87cbe1b.

The fixed tests and expectations are in first/ and first/oracles.json.
raw/original holds the first CLI outputs at 56d89e26; the two
raw/original-extent-*-fault.log files contain the initial OOM classification
failures. raw/final contains the corresponding measurements on the published
tree. Its C output and native outcomes are also tracked by raw/final-native.json.
The normal, address and undefined sanitizer summaries, 18 existing related
tests and the allocation failure results are in the corresponding raw logs.
Intermediate red logs preserve the initial named Copy failure and the
overbroad post-state attempt that changed an existing rejection diagnostic.

raw/local-pin.txt, the two full-index diffs, public commit/PR GET and natural
run/job GETs record the publication. raw/option-a.txt records the internal
P review. The natural Required jobs may continue after handoff.

After a fresh clone, run `python3 -B verify-evidence.py check .` in the member
directory and compare the manifest and three identity fields.
MD
python3 -B "$verify" create "$stage/$member" > evidence-manifest.txt
git -C "$stage" init -q -b "$branch"
git -C "$stage" add -- "$member"
git -C "$stage" -c user.name='Track P' -c user.email=track-p@users.noreply.github.com commit -qm 'Archive #2338 same span call and copied extent OOM evidence'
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
for file in final-main-full-index.diff final-repair-full-index.diff public-pr-get.json public-jobs-summary.json final-normal-confirm.log final-address-ctest.log final-undefined-ctest.log final-related-ctest.log original-measure.jsonl option-a.txt; do
    cmp "raw/$file" "$restore/$member/raw/$file"
done
cmp first/03_same_span_stream.nl "$restore/$member/first/03_same_span_stream.nl"
cmp first/08_copied_extent_fault.nl "$restore/$member/first/08_copied_extent_fault.nl"
date -u +%FT%TZ > evidence-verified-at.txt
cat evidence-pin.txt evidence-restore-verified.txt evidence-verified-at.txt
