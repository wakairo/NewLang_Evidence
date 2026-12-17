#!/usr/bin/env bash
set -euo pipefail
branch=archive/p2311-integer-loan-control-20261217
remote=https://github.com/wakairo/NewLang_Evidence.git
stage=evidence-stage
restore=evidence-restore
member=p2311-integer-loan-control
verify=/workspace/scratch/p2304/verify-evidence.py
export GIT_TERMINAL_PROMPT=0
remote_git() {
    git -c credential.helper= -c 'credential.helper=!gh auth git-credential' "$@"
}
test ! -e "$stage"
test ! -e "$restore"
remote_git ls-remote "$remote" HEAD "refs/heads/$branch" > evidence-preflight.txt
test "$(wc -l < evidence-preflight.txt)" -eq 1
for mode in normal address undefined; do
    test "$(cat "raw/$mode-qualification.status")" = 0
    test "$(cat "raw/$mode-qualification/status.txt")" = "1560/1560 pass"
done
test -s raw/public-pin.json
test -s raw/public-ci.json
test -s raw/final-qualification.json
mkdir "$stage"
python3 -B - "$stage/$member" <<'PY'
import gzip
import hashlib
from pathlib import Path
import shutil
import sys

out = Path(sys.argv[1])
out.mkdir()
for name in ("originals", "controls", "controls-extra"):
    shutil.copytree(name, out / name)
selected = (
    "baseline", "loan-candidate", "control-candidate", "control-repair",
    "qualified-gcc", "qualified-clang-23", "final-oracles-gcc",
    "final-oracles-clang-23", "standard-oracles-gcc", "standard-oracles-clang-23",
    "compatibility-baseline", "adjacent-control",
    "normal-nopie-attempt", "normal-intermediate-qualification",
    "normal-reused-build-attempt", "sanitizer-prebuild",
    "normal-qualification", "address-qualification",
    "undefined-qualification",
)
local_admin = {"Track-P-memo.md", "prior-worktree-cleanup.txt", "prior-build-reclaimed.txt",
               "old-clean-checkouts-cleanup.json", "old-clean-checkouts-inventory.json",
               "old-clean-checkouts-progress.json", "retired-adopted-worktrees.json",
               "retired-build-object-inventory.json", "recent-clean-checkouts-inventory.json",
               "retired-recent-adopted-worktrees.json"}
paths = [path for path in Path("raw").iterdir()
         if path.is_file() and path.name not in local_admin]
paths.extend(path for name in selected for path in (Path("raw") / name).rglob("*")
             if path.is_file())
compressed = []
for path in paths:
    assert not path.is_symlink()
    with path.open("rb") as stream:
        assert stream.read(4) != b"\x7fELF", path
    relative = path.relative_to("raw")
    dest = out / "raw" / relative
    dest.parent.mkdir(parents=True, exist_ok=True)
    if path.stat().st_size > 1000000:
        with path.open("rb") as stream, Path(str(dest) + ".gz").open("wb") as target:
            with gzip.GzipFile(filename="", mode="wb", fileobj=target, mtime=0) as zipped:
                shutil.copyfileobj(stream, zipped)
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        compressed.append(f"{digest}\t{path.stat().st_size}\t{relative}")
    else:
        shutil.copyfile(path, dest)
(out / "compressed-members.tsv").write_text("".join(row + "\n" for row in compressed))
for name in ("qualify.py", "qualify-full.py", "recheck-final.sh", "measure.py",
             "verify-final-qualification.py", "recover-sanitizer-qualification.py",
             "pack-ctest-outputs.py",
             "inspect-first.c", "inspect-control.c", "archive-p2311.sh"):
    shutil.copyfile(name, out / name)
shutil.copyfile("/workspace/scratch/p2304/verify-evidence.py", out / "verify-evidence.py")
PY
python3 -B "$verify" create "$stage/$member" > evidence-manifest.txt
git -C "$stage" init -q -b "$branch"
git -C "$stage" add -- "$member"
git -C "$stage" -c user.name='Track P' -c user.email=track-p@users.noreply.github.com commit -qm 'Preserve #2311 original oracles and final qualification'
head=$(git -C "$stage" rev-parse HEAD)
tree=$(git -C "$stage" rev-parse HEAD^{tree})
printf '%s %s\n' "$head" "$tree" > evidence-pin.txt
remote_git -C "$stage" push "$remote" "$head:refs/heads/$branch" > evidence-push.log 2>&1
remote_git ls-remote "$remote" "refs/heads/$branch" > evidence-ref.txt
printf '%s\trefs/heads/%s\n' "$head" "$branch" | cmp - evidence-ref.txt
remote_git clone --depth=1 --single-branch --no-tags --no-local --branch "$branch"     "$remote" "$restore" > evidence-restore.log 2>&1
test "$(git -C "$restore" rev-parse HEAD)" = "$head"
test "$(git -C "$restore" rev-parse HEAD^{tree})" = "$tree"
test ! -e "$restore/.git/objects/info/alternates"
python3 -B "$verify" check "$restore/$member" > evidence-restore-verified.txt
cmp evidence-manifest.txt evidence-restore-verified.txt
cmp raw/public-pin.json "$restore/$member/raw/public-pin.json"
cmp raw/public-ci.json "$restore/$member/raw/public-ci.json"
for original in originals/r2303/*.nl originals/r2308/*.nl     originals/r2303/ORACLE.md originals/r2303/PREDICTIONS.md originals/r2308/oracle.json; do
    cmp "$original" "$restore/$member/$original"
done
python3 -B - "$restore/$member" <<'CHECKPY'
import gzip
import hashlib
from pathlib import Path
import sys

root = Path(sys.argv[1])
for row in (root / "compressed-members.tsv").read_text().splitlines():
    digest, count, relative = row.split("\t")
    with gzip.open(root / "raw" / (relative + ".gz"), "rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == digest
        assert stream.tell() == int(count)
print("Compressed raw members restored to their original size and SHA-256")
CHECKPY
cat evidence-pin.txt evidence-restore-verified.txt
