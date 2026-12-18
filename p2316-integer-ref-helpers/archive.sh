#!/usr/bin/env bash
set -euo pipefail
branch=archive/p2316-integer-ref-helpers-20261218
remote=https://github.com/wakairo/NewLang_Evidence.git
member=p2316-integer-ref-helpers
stage=evidence-stage
restore=evidence-restore
verify=/workspace/scratch/p2304/verify-evidence.py
export GIT_TERMINAL_PROMPT=0
remote_git() {
    git -c credential.helper= -c 'credential.helper=!gh auth git-credential' "$@"
}
test ! -e "$stage"
test ! -e "$restore"
test -s raw/public-pin.json
test -s raw/public-synthetic.txt
test -s raw/initial-ci.json
sha256sum -c raw/first-frozen-inputs.sha256
test -z "$(git -C source status --porcelain)"
remote_git ls-remote "$remote" HEAD "refs/heads/$branch" >evidence-preflight.txt
test "$(wc -l <evidence-preflight.txt)" -eq 1
mkdir -p "$stage/$member"
python3 -B - "$stage/$member" <<'PY'
import re
import shutil
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

out = Path(sys.argv[1])
raw = Path("raw")
qualified = {mode: ET.parse(raw / f"final-{mode}.xml").getroot()
             for mode in ("normal", "address", "undefined")}
for mode, count in (("normal", "36"), ("address", "5"), ("undefined", "2")):
    suite = qualified[mode]
    assert suite.get("tests") == count, (mode, suite.attrib)
    assert all(suite.get(key) == "0" for key in ("failures", "disabled", "skipped"))
    assert len(suite.findall("testcase")) == int(count)
    assert all(test.get("status") == "run" for test in suite.findall("testcase"))

directories = (
    "first-base", "first-frozen", "after-named", "after-pointer",
    "final-gcc", "final-clang",
)
files = (
    "FIRST.md", "configure-normal.log", "base-build.log", "base-tool-sha256.txt",
    "first-frozen-inputs.sha256", "first-frozen.log", "named-build.log",
    "after-named.log", "pointer-build.log", "after-pointer.log",
    "local-pin.txt", "final.diff", "final-paths.txt", "final-diff.bytes",
    "final-diff.sha256", "public-refs.txt", "public-all-refs.txt",
    "public-synthetic.txt", "public-pin.json", "initial-ci.json",
    "address-configure.log", "undefined-configure.log",
    "final-tools.txt", "final-gcc.log", "final-clang.log",
    "final-clang-ctest-case.log", "final-format.log",
)
paths = [raw / name for name in files]
for name in directories:
    paths.extend(p for p in (raw / name).rglob("*") if not p.is_dir())
for mode in qualified:
    paths.extend(raw / name for name in (
        f"final-{mode}.log", f"final-{mode}.xml", f"final-{mode}-build.log",
        f"{mode}-qualified-pin.txt", f"{mode}-ctest-selection.txt"))
paths.extend(Path("cases").glob("*.nl"))
for p in paths:
    assert p.is_file() and not p.is_symlink(), p
    with p.open("rb") as stream:
        assert stream.read(4) != b"\x7fELF", p
    destination = out / p
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(p, destination)

shutil.copyfile("source/tests/p2316/branch-write-ref.nl", out / "branch-write-ref.nl")
for path in ("replay.py", "qualify.sh", "archive.sh"):
    shutil.copyfile(path, out / path)
(out / "README.md").write_text("""# #2316 | Track P evidence

The frozen P inputs are in cases/. Their exact sizes, SHA-256 digests,
first outcomes and native oracles are recorded in raw/FIRST.md:

https://github.com/wakairo/NewLang_Compiler/issues/2316#issuecomment-7826462285

raw/first-frozen/ contains the original CHECK, owned observer, C17,
named-output and native process receipts on 045f73826a62e121498523fb2580f7cc6b42ff98.
raw/first-base/ is the earlier exploratory baseline, separate from FIRST.
raw/after-named/ and raw/after-pointer/ are intermediate measurements.

raw/public-pin.json and raw/public-synthetic.txt record Draft PR #2318 on
0f3e847abcce898b8adccccba5591fcad358e141. raw/final.diff is the matching
22-path full-index diff. raw/initial-ci.json records the natural PR runs
when their initial jobs were observed.

raw/final-gcc/ and raw/final-clang/ replay the 14 frozen inputs using freshly
built final-tree compiler and observer binaries. branch-write-ref.nl is an
additional branch/caller loan control. The normal, Address/LeakSanitizer and
UndefinedBehaviorSanitizer JUnit receipts record only selected local runs.
The Required CI runs cover the full matrix. The public corpus here belongs
to P; #2315 keeps custody of its independent sources and oracles.

From this directory, replay.py takes compiler, observer, frozen input
directory, a new raw output directory and a host C compiler. Build the
newlangc and p2227_observe targets in the pinned compiler worktree.
qualify.sh records the selected CTest invocations in each configured build.
""", encoding="utf-8")
PY
cp "$verify" "$stage/$member/verify-evidence.py"
python3 -B "$verify" create "$stage/$member" >evidence-manifest.txt
git -C "$stage" init -q -b "$branch"
git -C "$stage" add -- "$member"
git -C "$stage" -c user.name='Track P' -c user.email=track-p@users.noreply.github.com commit -qm 'Preserve #2316 FIRST, strict C17 oracles, and qualification'
head=$(git -C "$stage" rev-parse HEAD)
tree=$(git -C "$stage" rev-parse HEAD^{tree})
printf '%s %s\n' "$head" "$tree" >evidence-pin.txt
remote_git -C "$stage" push --no-follow-tags "$remote" "$head:refs/heads/$branch" >evidence-push.log 2>&1
remote_git ls-remote "$remote" "refs/heads/$branch" >evidence-ref.txt
printf '%s\trefs/heads/%s\n' "$head" "$branch" | cmp - evidence-ref.txt
remote_git clone --depth=1 --single-branch --no-tags --no-local --branch "$branch" "$remote" "$restore" >evidence-restore.log 2>&1
test "$(git -C "$restore" rev-parse HEAD)" = "$head"
test "$(git -C "$restore" rev-parse HEAD^{tree})" = "$tree"
test ! -e "$restore/.git/objects/info/alternates"
python3 -B "$verify" check "$restore/$member" >evidence-restore-verified.txt
cmp evidence-manifest.txt evidence-restore-verified.txt
cmp raw/public-pin.json "$restore/$member/raw/public-pin.json"
(
    cd "$restore/$member"
    sha256sum -c raw/first-frozen-inputs.sha256
)
date -u +%FT%TZ >evidence-verified-at.txt
cat evidence-pin.txt evidence-restore-verified.txt evidence-verified-at.txt
