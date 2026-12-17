#!/usr/bin/env bash
set -euo pipefail
out=/workspace/scratch/p2304-repair
member=p2304-assert-argv-repair
branch=archive/p2304-assert-argv-repair-20261217
url=https://github.com/wakairo/NewLang_Evidence.git
stage="$out/evidence-stage"
fresh="$out/evidence-restore"
export GIT_TERMINAL_PROMPT=0
git_remote() {
    git -c credential.helper= -c 'credential.helper=!gh auth git-credential' "$@"
}
test ! -e "$stage" && test ! -e "$fresh"
test "$(git_remote ls-remote "$url" "refs/heads/$branch" | wc -l)" -eq 0
mkdir "$stage"
python3 -B - "$out" "$stage/$member" <<'PY'
from pathlib import Path
import shutil
import sys
source, stage = map(Path, sys.argv[1:])
stage.mkdir()
files = '''README.md option-a-review.txt public-pin.json public-ci.json
repair-full-index.diff combined-full-index.diff normal-build.log
normal-first-ctest.log normal-wide-ctest.log normal-final-build.log
normal-final-ctest.log asan-build-fixed.log asan-fixed-ctest.log
ubsan-configure.log ubsan-build.log ubsan-fixed-ctest.log
archive-repair.sh'''.split()
for name in files:
    entry = source / name
    assert entry.is_file() and not entry.is_symlink(), entry
    shutil.copy2(entry, stage / name)
for name in ('original', 'final-address', 'final-undefined'):
    entry = source / name
    for path in entry.rglob('*'):
        assert not path.is_symlink() and (path.is_file() or path.is_dir()), path
        if path.is_file():
            with path.open('rb') as stream:
                assert stream.read(4) != b'\x7fELF', path
    shutil.copytree(entry, stage / name)
PY
python3 -B /workspace/scratch/p2304/verify-evidence.py create "$stage/$member" > "$out/archive-manifest.txt"
git -C "$stage" init -q -b "$branch"
git -C "$stage" add -- "$member"
git -C "$stage" -c 'user.name=Track P' -c 'user.email=track-p@users.noreply.github.com' commit -qm 'Preserve Track P 2304 repair evidence'
head=$(git -C "$stage" rev-parse HEAD)
tree=$(git -C "$stage" rev-parse HEAD^{tree})
printf '%s %s\n' "$head" "$tree" > "$out/archive-pin.txt"
git_remote -C "$stage" push "$url" "$head:refs/heads/$branch" > "$out/archive-push.log" 2>&1
git_remote ls-remote "$url" "refs/heads/$branch" > "$out/archive-ref.txt"
printf '%s\trefs/heads/%s\n' "$head" "$branch" | cmp - "$out/archive-ref.txt"
git_remote clone --depth=1 --single-branch --no-tags --no-local --branch "$branch" "$url" "$fresh" > "$out/archive-restore.log" 2>&1
test "$(git -C "$fresh" rev-parse HEAD)" = "$head"
test "$(git -C "$fresh" rev-parse HEAD^{tree})" = "$tree"
test ! -e "$fresh/.git/objects/info/alternates"
test -z "$(git -C "$fresh" status --porcelain --untracked-files=all)"
python3 -B /workspace/scratch/p2304/verify-evidence.py check "$fresh/$member" > "$out/archive-restore-verified.txt"
cmp "$out/archive-manifest.txt" "$out/archive-restore-verified.txt"
cmp "$out/original/job-154076957196.log" "$fresh/$member/original/job-154076957196.log"
cmp "$out/original/job-154076956876.log" "$fresh/$member/original/job-154076956876.log"
cmp "$out/public-pin.json" "$fresh/$member/public-pin.json"
cmp "$out/public-ci.json" "$fresh/$member/public-ci.json"
cat "$out/archive-pin.txt" "$out/archive-restore-verified.txt"
