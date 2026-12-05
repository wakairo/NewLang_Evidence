#!/usr/bin/env bash
set -euo pipefail
root="$PWD"
record="$PWD/run-recorded.sh"
source="$PWD/source"
prior=fc3674df2cd7f926217de1843f5bed236ecf87af
candidate=17705e3fc503b4835eeb1a2a3aef5979a9060a40
branch=p2132-private-rehearsal-on-2130
scratch=$(mktemp -d /dev/shm/p2132-rehearse.XXXXXX)
worktree="$scratch/source"
cleanup() {
    if [[ -f "$worktree/.git" ]]; then
        if git -C "$worktree" rev-parse --verify -q CHERRY_PICK_HEAD >/dev/null; then
            git -C "$worktree" cherry-pick --abort
        fi
        git -C "$source" worktree remove "$worktree"
    fi
    rm -rf -- "$scratch"
}
trap cleanup EXIT
gh api repos/wakairo/NewLang_Compiler/pulls/2130 > receipts/p2130.rehearsal.get.json
jq -e --arg p "$prior" '.head.sha == $p' receipts/p2130.rehearsal.get.json >/dev/null
git -C "$source" worktree add --detach --no-checkout "$worktree" "$prior"
git -C "$worktree" sparse-checkout set --no-cone '/.clang-format' '/src/' '/tests/p2058/'
git -C "$worktree" checkout -b "$branch" "$prior"
if bash "$record" "$root/receipts/rehearsal-initial-cherry-pick" git -C "$worktree" cherry-pick "$candidate"; then
    exit 2
fi
git -C "$worktree" diff --name-only --diff-filter=U > receipts/rehearsal-conflict.txt
cmp <(printf 'tests/p2058/run.py\n') receipts/rehearsal-conflict.txt
git -C "$worktree" checkout --ours -- tests/p2058/run.py
python3 - "$worktree/tests/p2058/run.py" <<'PY_RESOLVE'
from pathlib import Path
import sys

path = Path(sys.argv[1])
data = path.read_text()

def replace_once(old, new):
    global data
    assert data.count(old) == 1, old
    data = data.replace(old, new)

replace_once('    source = (root / "update.nl").read_text()\n',
             '    source = (root / "update.nl").read_text()\n    entry_tail = "\\n    unit\\n}\\n"\n')
replace_once('    missing = "[P6-EXHAUSTIVENESS]: every variant requires exactly one arm"',
             '''    cases += tuple(
        ("implicit-entry-" + name, changed(sample, entry_tail, "\\n}\\n"), *expected)
        for name, sample, *expected in cases
        if name in ("some", "none", "destination-first-some", "destination-first-none")
    )
    missing = "[P6-EXHAUSTIVENESS]: every variant requires exactly one arm"''')
replace_once('    with TemporaryDirectory(prefix="p2058-array4-update-") as directory:',
             '''    rejects += (
        ("implicit-entry-bounds",
         changed(changed(source, entry_tail, "\\n}\\n"), "usize(1)", "usize(4)"),
         "ARRAY4-INDEX-BOUNDS"),
        ("scalar-entry-tail", changed(source, entry_tail, "\\n    u8(71)\\n}\\n"),
         "ARRAY4-FORM-UNSUPPORTED"),
        ("abrupt-entry-return", changed(source, entry_tail, "\\n    return unit;\\n}\\n"),
         "ARRAY4-FORM-UNSUPPORTED"),
    )
    with TemporaryDirectory(prefix="p2058-array4-update-") as directory:''')
replace_once('        for name, sample, variant, field, old, post, index, dst_first in cases:',
             '        emitted = {}\n        for name, sample, variant, field, old, post, index, dst_first in cases:')
replace_once('            code = emit(compiler, path, sample, True)',
             '''            code = emit(compiler, path, sample, True)
            if name.startswith("implicit-entry-"):
                assert code == emitted[name.removeprefix("implicit-entry-")]
            emitted[name] = code''')
replace_once('        for name in ("some", "none", "destination-first-some", "destination-first-none"):',
             '''        for name in ("some", "none", "destination-first-some", "destination-first-none",
                     "implicit-entry-some", "implicit-entry-none",
                     "implicit-entry-destination-first-some",
                     "implicit-entry-destination-first-none"):''')
path.write_text(data)
PY_RESOLVE
git -C "$worktree" add tests/p2058/run.py
git -C "$worktree" diff --cached --check
GIT_EDITOR=true git -C "$worktree" cherry-pick --continue
git -C "$worktree" show -s --format='%H%n%T%n%P' > receipts/rehearsal-pin.txt
git -C "$worktree" diff --full-index --binary HEAD^ HEAD > receipts/rehearsal.diff
cat receipts/rehearsal-pin.txt
git -C "$worktree" diff --stat HEAD^ HEAD
sha256sum receipts/rehearsal.diff
