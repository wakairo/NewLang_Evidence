#!/usr/bin/env bash
set -euo pipefail
out=/workspace/scratch/p2304
member=p2304-contracts-assume
branch=archive/p2304-contracts-assume-20261217
url=https://github.com/wakairo/NewLang_Evidence.git
stage="$out/evidence-stage"
fresh="$out/evidence-restore"
export GIT_TERMINAL_PROMPT=0
git_remote() {
    git -c credential.helper= -c 'credential.helper=!gh auth git-credential' "$@"
}
test ! -e "$stage"
test ! -e "$fresh"
git_remote ls-remote "$url" HEAD "refs/heads/$branch" > "$out/evidence-preflight.txt"
test "$(wc -l < "$out/evidence-preflight.txt")" -eq 1
df -B1 . > "$out/archive-before.txt"
df -Pi . >> "$out/archive-before.txt"
mkdir "$stage"
python3 -B - "$out" "$stage/$member" <<'PY'
from pathlib import Path
import shutil
import sys

source, stage = map(Path, sys.argv[1:])
stage.mkdir()
files = '''README.md issue.json ACTUAL.json FIRST.json baseline.py baseline.log
first-identities.txt private-pin.txt final-pin.txt variant.py variant.log format.log
default-comparison.txt candidate.diff review.txt public-pin.json public-ci.json
normal-inventory.json normal-build.log normal-ctest.log normal-ctest.status
normal-ctest-details.log normal-targets.txt qualify-sanitizers.sh archive.sh
verify-evidence.py build-first.log configure.log first-ctest.log first-ctest.status
fault-build.log build-mode-equivalence.txt pre-push-refs.txt post-push-refs.txt
push.log public-refs.txt synthetic-fetch.log'''.split()
for mode in ('address', 'undefined'):
    files.extend(mode+'-'+suffix for suffix in ('configure.log', 'build.log', 'start.txt',
        'end.txt', 'binaries.txt', 'inventory.json', 'ctest.status', 'ctest.log', 'ctest-details.log'))
for name in files:
    entry = source / name
    assert entry.is_file() and not entry.is_symlink(), entry
    shutil.copy2(entry, stage / name)
for name in ('normal-build.log', 'normal-ctest.log', 'normal-ctest.status',
             'normal-ctest-details.log', 'normal-inventory.json', 'normal-targets.txt'):
    entry = source / 'initial-expanded-run' / name
    target = stage / 'initial-expanded-run' / name
    target.parent.mkdir(exist_ok=True)
    shutil.copy2(entry, target)
for name in ('first', 'baseline', 'frozen-variant', 'profile-boundary', 'final-cases', 'option-a'):
    entry = source / name
    for path in entry.rglob('*'):
        assert not path.is_symlink() and (path.is_file() or path.is_dir()), path
        if path.is_file():
            with path.open('rb') as stream:
                assert stream.read(4) != b'\x7fELF', path
    shutil.copytree(entry, stage / name)
PY
python3 -B "$out/verify-evidence.py" create "$stage/$member" > "$out/archive-manifest.txt"
git -C "$stage" init -q -b "$branch"
git -C "$stage" add -- "$member"
git -C "$stage" -c "user.name=$(git show -s --format=%an HEAD)" \
    -c "user.email=$(git show -s --format=%ae HEAD)" commit -qm 'Preserve Track P 2304 contracts mode evidence'
head=$(git -C "$stage" rev-parse HEAD)
tree=$(git -C "$stage" rev-parse HEAD^{tree})
printf '%s %s\n' "$head" "$tree" > "$out/archive-pin.txt"
git_remote -C "$stage" push "$url" "$head:refs/heads/$branch" > "$out/archive-push.log" 2>&1
git_remote ls-remote "$url" "refs/heads/$branch" > "$out/archive-ref.txt"
printf '%s\trefs/heads/%s\n' "$head" "$branch" | cmp - "$out/archive-ref.txt"
start=$(date +%s)
git_remote clone --depth=1 --single-branch --no-tags --no-local --branch "$branch" "$url" "$fresh" \
    > "$out/archive-restore.log" 2>&1
test "$(git -C "$fresh" rev-parse HEAD)" = "$head"
test "$(git -C "$fresh" rev-parse HEAD^{tree})" = "$tree"
test ! -e "$fresh/.git/objects/info/alternates"
test -z "$(git -C "$fresh" status --porcelain --untracked-files=all)"
python3 -B "$out/verify-evidence.py" check "$fresh/$member" > "$out/archive-restore-verified.txt"
cmp "$out/archive-manifest.txt" "$out/archive-restore-verified.txt"
test "$(sha256sum "$fresh/$member/first/division.pank" | cut -d' ' -f1)" = 3172fb14e661e22e123d639d671e9e235fa93c7e366a66f65b0833839078fd32
test "$(cat "$fresh/$member/baseline/division/assume-stdout.status")" = 2
test ! -s "$fresh/$member/baseline/division/assume-stdout.stdout"
cmp "$out/public-pin.json" "$fresh/$member/public-pin.json"
cmp "$out/public-ci.json" "$fresh/$member/public-ci.json"
printf '%s seconds\n' "$(( $(date +%s)-start ))" > "$out/archive-restore-time.txt"
cat "$out/archive-pin.txt" "$out/archive-restore-verified.txt" "$out/archive-restore-time.txt"
