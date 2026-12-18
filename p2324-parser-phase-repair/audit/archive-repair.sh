#!/usr/bin/env bash
set -euo pipefail
umask 077
cd "$(dirname "$0")"
export GIT_TERMINAL_PROMPT=0
export PATH=/workspace/newlang-tools/bin:$PATH
export TMPDIR="$PWD/tmp"
repo=https://github.com/wakairo/NewLang_Evidence.git
branch=archive/p2324-parser-phase-repair-20261218
member=p2324-parser-phase-repair
verify=/workspace/scratch/p2304/verify-evidence.py
head=3234e5ba08708dd0d871493f411acb24b3f2e2f9
old=122f265a850cf883894675358c8f54670b0faa28
base=86776fac35ad32b7fcdbdee46398dcd1dd10ad19

remote_git() {
    git -c credential.helper= -c 'credential.helper=!gh auth git-credential' "$@"
}

test "$(git -C ../source rev-parse HEAD HEAD^ HEAD~3)" = "$head"$'\n'"$old"$'\n'"$base"
test -z "$(git -C ../source status --porcelain)"
test ! -e evidence-stage
test ! -e evidence-restore
remote_git ls-remote --symref "$repo" HEAD "refs/heads/$branch" > raw/evidence-preflight.txt
rg -q '^ref: refs/heads/main' raw/evidence-preflight.txt
if rg -q "refs/heads/$branch" raw/evidence-preflight.txt; then
    exit 2
fi
if rg -l '\bgh[opsu]_[A-Za-z0-9]{20,}|\bgithub_pat_[A-Za-z0-9_]{20,}|[?&]sig=[A-Za-z0-9%]{25}' raw/required-*-attempt1.log; then
    exit 2
fi
test -s raw/ACTUAL.md
test -s raw/C-RELEASE.md
test -s raw/public-identity.json
(cd first && sha256sum -c inputs.sha256) > raw/first-verified.txt
sha256sum raw/required-*-attempt1.log > raw/original-ci-digests.txt
sha256sum clang/newlangc gcc-release/newlangc asan/newlangc > raw/compiler-binaries.sha256
df --block-size=1 -P . > raw/disk-archive-bytes.txt
df -Pi . > raw/disk-archive-inodes.txt

stage=evidence-stage/$member
mkdir -p "$stage/raw" "$stage/audit"
cp -R first "$stage/"
cp -R raw/{first,final,final-audited} "$stage/raw/"
cp archive-repair.sh "$stage/audit/"
cp audit/{parse-probe.c,measure.py,measure-first-version.py} "$stage/audit/"
cp "$verify" "$stage/verify-evidence.py"
cp raw/{required-*-attempt1.log,original-ci-digests.txt,C-RELEASE.md,ACTUAL.md,local-parser-first.log,build-*.log,configure-*.log,first-matrix.txt,final-matrix.txt,final-audited-matrix.txt,audit-assertions.txt,first-verified.txt,repair-first-focused.log,focused-*.log,clang-inventory.json,p5-native.txt,format.log,candidate-pin.txt,follow-up.diff,full.diff,diff-digests.txt,follow-up-paths.txt,prepush-refs.txt,postpush-refs.txt,push.log,public-identity.json,compiler-binaries.sha256,disk-archive-bytes.txt,disk-archive-inodes.txt,evidence-preflight.txt} "$stage/raw/"
cat > "$stage/README.md" <<'DOC'
# #2324 P parser phase repair

Original production and FIRST evidence remains in the separate archive at
b9251325b35a781e2ed6c2d5bc60aa9394f3a1a4. This cohort contains the
follow-up authorized in #2324 comment 7835840980.

The unchanged public first HEAD 122f265a850cf883894675358c8f54670b0faa28
failed two existing parser tests in Required run 50260738825. The Clang,
GCC and GCC Release job logs are preserved as downloaded through GitHub.
The old C test files and exact eight original recursive inputs are in
first/. The audit probe prints SOURCE and semantic registration status
separately. The raw first recording retains its original JSON keys. At
final-audited the absent-path preservation Boolean has a distinct key
from the absent-path compiler exit record.

The repair HEAD 3234e5ba08708dd0d871493f411acb24b3f2e2f9 retains the
initial HEAD as sole parent. The certified local selection is Clang 48,
GCC Release 16, ASan/LSan 8. The Option<u32>::None program with a unit
entry observes 41 under GCC and Clang strict C17 at O0/O2. Fourteen
rejected inputs maintain zero stdout and named output preservation.
The source parser/malformed syntax and the skipped referent traversal
are measured at their own layers. No private R material is included.

The public-identity.json file records the PR, exact git and target-workflow
identity and the first job states. Hosted Required completion is separate.
Use python3 -B verify-evidence.py check . to verify the whole archive.
DOC

python3 -B "$verify" create "$stage" > evidence-manifest.txt
git -C evidence-stage init -q -b "$branch"
git -C evidence-stage add -- "$member"
git -C evidence-stage -c user.name='Track P' -c user.email=track-p@users.noreply.github.com     commit -qm 'Archive original #2326 parser RED and focused phase repair'
commit=$(git -C evidence-stage rev-parse HEAD)
tree=$(git -C evidence-stage rev-parse HEAD^{tree})
printf '%s %s\n' "$commit" "$tree" > evidence-pin.txt
remote_git -C evidence-stage push --no-follow-tags "$repo" "$commit:refs/heads/$branch" > evidence-push.log 2>&1
remote_git ls-remote "$repo" "refs/heads/$branch" > evidence-ref.txt
printf '%s\trefs/heads/%s\n' "$commit" "$branch" | cmp - evidence-ref.txt
remote_git clone --depth=1 --single-branch --no-tags --no-local --branch "$branch" "$repo" evidence-restore > evidence-restore.log 2>&1
test "$(git -C evidence-restore rev-parse HEAD HEAD^{tree})" = "$commit"$'\n'"$tree"
test ! -e evidence-restore/.git/objects/info/alternates
python3 -B "$verify" check "evidence-restore/$member" > evidence-restored.txt
cmp evidence-manifest.txt evidence-restored.txt
cmp raw/required-clang-attempt1.log "evidence-restore/$member/raw/required-clang-attempt1.log"
cmp raw/public-identity.json "evidence-restore/$member/raw/public-identity.json"
(cd "evidence-restore/$member/first" && sha256sum -c inputs.sha256) > evidence-first-restored.txt
date -u +%FT%TZ > evidence-restored-at.txt
cat evidence-pin.txt evidence-restored.txt evidence-restored-at.txt
