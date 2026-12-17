#!/usr/bin/env bash
set -euo pipefail
work=/workspace/scratch/p2307
raw="$work/raw"
member=p2307-lexical-loan
branch=archive/p2307-lexical-loan-20261217
url=https://github.com/wakairo/NewLang_Evidence.git
stage="$work/evidence-stage"
fresh="$work/evidence-restore"
verify=/workspace/scratch/p2304/verify-evidence.py
export GIT_TERMINAL_PROMPT=0
git_remote() {
    git -c credential.helper= -c 'credential.helper=!gh auth git-credential' "$@"
}
test ! -e "$stage"
test ! -e "$fresh"
git_remote ls-remote "$url" HEAD "refs/heads/$branch" > "$work/evidence-preflight.txt"
test "$(wc -l < "$work/evidence-preflight.txt")" -eq 1
df -B1 "$work" > "$work/archive-capacity-before.txt"
df -Pi "$work" >> "$work/archive-capacity-before.txt"
mkdir "$stage"
python3 -B - "$raw" "$stage/$member" <<'PY'
from pathlib import Path
import shutil
import sys

raw, out = map(Path, sys.argv[1:])
out.mkdir()
dirs = ('first-inputs', 'r-original', 'first-observation', 'candidate-1',
        'native-clang-fixed', 'wide-usize-fixed', 'r-replay-0cf1b3b',
        'address-p1208-oom', 'undefined-p1208-oom')
for name in dirs:
    folder = raw / name
    assert folder.is_dir() and not folder.is_symlink(), folder
    for path in folder.rglob('*'):
        assert not path.is_symlink(), path
        if path.is_dir():
            continue
        assert path.is_file(), path
        with path.open('rb') as stream:
            assert stream.read(4) != b'\x7fELF', path
    shutil.copytree(folder, out / name)
for path in raw.iterdir():
    if path.is_dir():
        continue
    assert path.is_file() and not path.is_symlink(), path
    assert path.suffix in ('.txt', '.json', '.log', '.sha256', '.sh', '.diff',
                           '.status', '.stdout', '.stderr', '.pank', '.md')
    with path.open('rb') as stream:
        assert stream.read(4) != b'\x7fELF', path
    shutil.copy2(path, out / path.name)
assert (out / 'normal-final-ctest.status').read_text().strip() == '0'
assert (out / 'address-ctest.status').read_text().strip() == '0'
assert (out / 'undefined-ctest.status').read_text().strip() == '0'
PY
python3 -B "$verify" create "$stage/$member" > "$work/archive-manifest.txt"
git -C "$stage" init -q -b "$branch"
git -C "$stage" add -- "$member"
git -C "$stage" -c 'user.name=Track P' -c 'user.email=track-p@users.noreply.github.com' commit -qm 'Preserve Track P #2307 lexical loan qualification'
head=$(git -C "$stage" rev-parse HEAD)
tree=$(git -C "$stage" rev-parse HEAD^{tree})
printf '%s %s\n' "$head" "$tree" > "$work/archive-pin.txt"
git_remote -C "$stage" push "$url" "$head:refs/heads/$branch" > "$work/archive-push.log" 2>&1
git_remote ls-remote "$url" "refs/heads/$branch" > "$work/archive-ref.txt"
printf '%s\trefs/heads/%s\n' "$head" "$branch" | cmp - "$work/archive-ref.txt"
git_remote clone --depth=1 --single-branch --no-tags --no-local --branch "$branch" "$url" "$fresh" > "$work/archive-restore.log" 2>&1
test "$(git -C "$fresh" rev-parse HEAD)" = "$head"
test "$(git -C "$fresh" rev-parse HEAD^{tree})" = "$tree"
test ! -e "$fresh/.git/objects/info/alternates"
test -z "$(git -C "$fresh" status --porcelain --untracked-files=all)"
python3 -B "$verify" check "$fresh/$member" > "$work/archive-restore-verified.txt"
cmp "$work/archive-manifest.txt" "$work/archive-restore-verified.txt"
test "$(sha256sum "$fresh/$member/r-original/01-div-order-copy.nl" | cut -d' ' -f1)" = 1aa5e95c4868d5bf6b182961386014dd97ac24d407767918dfa3d6c2c167c136
test "$(sha256sum "$fresh/$member/r-original/03-div-other-value.nl" | cut -d' ' -f1)" = 7e2e6c8144f094df92c9b34f06da4b2fe4d0b853986762c44a3d4d08b6158896
cmp "$raw/original-R-RAW.md" "$fresh/$member/original-R-RAW.md"
cmp "$raw/public-pin.json" "$fresh/$member/public-pin.json"
cmp "$raw/public-ci.json" "$fresh/$member/public-ci.json"
cat "$work/archive-pin.txt" "$work/archive-restore-verified.txt"
