#!/usr/bin/env bash
set -euo pipefail
root="$PWD"
source="$PWD/source"
prior=471418268463ee2c68b9b0dca83cf40fface312d
candidate=426eb451f0851ad0dd204832132d2b065190d28a
branch=p2134-private-rehearsal-on-2133
scratch=$(mktemp -d /dev/shm/p2134-rehearse.XXXXXX)
checkout="$scratch/source"
cleanup() {
    if [[ -f "$checkout/.git" ]]; then
        if git -C "$checkout" rev-parse --verify -q CHERRY_PICK_HEAD >/dev/null; then
            git -C "$checkout" cherry-pick --abort
        fi
        git -C "$source" worktree remove "$checkout"
    fi
    rm -rf -- "$scratch"
}
trap cleanup EXIT
gh api repos/wakairo/NewLang_Compiler/pulls/2133 > receipts/p2133.rehearsal.get.json
jq -e --arg p "$prior" '.head.sha == $p' receipts/p2133.rehearsal.get.json >/dev/null
git -C "$source" worktree add --detach --no-checkout "$checkout" "$prior"
git -C "$checkout" sparse-checkout set --no-cone '/.clang-format' '/src/' '/tests/p2058/'
git -C "$checkout" checkout -b "$branch" "$prior"
if bash "$root/run-recorded.sh" "$root/receipts/rehearsal-initial-pick" git -C "$checkout" -c rerere.enabled=false cherry-pick "$candidate"; then
    exit 2
fi
git -C "$checkout" diff --name-only --diff-filter=U > receipts/rehearsal-conflicts.txt
cmp <(printf 'src/array4_source_internal.h\ntests/p2058/run.py\n') receipts/rehearsal-conflicts.txt
git -C "$checkout" checkout --theirs -- src/array4_source_internal.h tests/p2058/run.py
python3 - "$checkout" <<'PY_RESOLVE'
from pathlib import Path
import sys

root = Path(sys.argv[1])
header = root / "src/array4_source_internal.h"
text = header.read_text()
check = "        body->data.block.item_count < 5 || body->data.block.item_count > 7 ||\n        !nl_array4_unit_tail(source, body))"
assert text.count(check) == 1
header.write_text(text.replace(
    check, check.replace("!nl_array4_unit_tail(source, body))",
                         "(body->data.block.tail && !nl_array4_unit_tail(source, body)))"),
))
runner = root / "tests/p2058/run.py"
data = runner.read_text()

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
        if name in ("some", "none", "destination-first-some", "destination-first-none",
                    "direct-post-some", "direct-post-none", "first-direct-post", "second-direct-post")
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
replace_once('        for name, sample, variant, field, old, post, index, dst_first, direct in cases:',
             '        emitted = {}\n        for name, sample, variant, field, old, post, index, dst_first, direct in cases:')
replace_once('            code = emit(compiler, path, sample, True)',
             '''            code = emit(compiler, path, sample, True)
            if name.startswith("implicit-entry-"):
                assert code == emitted[name.removeprefix("implicit-entry-")]
            emitted[name] = code''')
replace_once('        for name in ("some", "none", "destination-first-some", "destination-first-none",\n                     "direct-post-some", "direct-post-none", "first-direct-post"):',
             '''        for name in ("some", "none", "destination-first-some", "destination-first-none",
                     "direct-post-some", "direct-post-none", "first-direct-post",
                     "implicit-entry-some", "implicit-entry-none",
                     "implicit-entry-destination-first-some",
                     "implicit-entry-destination-first-none",
                     "implicit-entry-direct-post-some", "implicit-entry-direct-post-none"):''')
runner.write_text(data)
PY_RESOLVE
fmt=$(realpath ../repo/.deps/toolchains/debian-13-x86_64-7c9921be7919a10d/newlang-llvm-23.1.3-linux-x64/bin/clang-format)
"$fmt" --dry-run --Werror "$checkout/src/array4.c" "$checkout/src/array4_source_internal.h"
git -C "$checkout" add src/array4_source_internal.h tests/p2058/run.py
git -C "$checkout" diff --cached --check
GIT_EDITOR=true git -C "$checkout" cherry-pick --continue
git -C "$checkout" show -s --format='%H%n%T%n%P' > receipts/rehearsal-pin.txt
git -C "$checkout" diff --binary --full-index HEAD^ HEAD > receipts/rehearsal.diff
cat receipts/rehearsal-pin.txt
sha256sum receipts/rehearsal.diff
