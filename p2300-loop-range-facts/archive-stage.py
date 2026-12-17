from pathlib import Path
import shutil
import sys

origin, member = map(lambda name: Path(name).resolve(), sys.argv[1:])
member.mkdir()
entries = """
README.md ACTUAL.json FIRST.json lease.json measure-cli.py first-identities.txt
base-build.log base-build.status base-compiler-verified.txt base-configure.log
base-pin.txt base-rebuilt-compiler.txt base-worktree.log first-adopted.tsv first-loans.tsv
reclaim-base-source.py base-source-restored.txt base-source-restored-fetch.log
base-source-cleanup-before.txt base-source-cleanup-after.txt
reclaim-regenerable.py baseline-capacity-receipt.json regenerable-plan.txt
regenerable-before.txt regenerable-after.txt regenerable-removed.txt regenerable-normal-verified.txt
adopted-p2287.tsv p2287-oracles.txt prototype-p2287.tsv p2287-baseline-comparison.txt
prototype-build.log prototype-build.status prototype-loans.tsv prototype-native.log
prototype-native.status prototype-regression.log prototype-regression.status prototype.tsv
repair-configure.log repair-regression.log repair-regression.status
fragment-profile.c fragment-repair-build.log fragment-repair-build.status
fragment-repair-configure.log fragment-repair-regression.log fragment-repair-regression.status
production-freeze.txt candidate-commit-order.txt candidate-diff-bytes.txt
candidate-diff-hash.txt candidate-full-index.diff candidate-paths.txt
qualify-normal.sh qualify-san.sh qualify-native.py audit-ctest.py
constant-exit-matrix.py constant-exit-matrix.tsv constant-exit-matrix.stderr constant-exit-matrix.status
final-tree-pin.txt final-format.log final-format.status final-configure.log final-configure.status
final-build.log final-build.status final-compiler-artifacts.sha256.txt final-disk-start.txt final-disk-end.txt
final-ctest-audit.txt final-ctest-inventory.json final-ctest-start.txt final-ctest-end.txt final-ctest.log final-ctest.status test-inventory-delta.txt
final-native-gcc.log final-native-gcc.status final-native-clang.log final-native-clang.status
internal-review.md internal-review.sha256.txt archive-stage.py verify-evidence.py archive-and-restore.sh cleanup.py
publish.sh pre-push-refs.txt post-push-refs.txt push.log pre-push-api.json
public-pin.json public-ci.json public-final-refs.txt synthetic-fetch.log
""".split()
for mode in ("address", "undefined"):
    entries.extend(f"{mode}-{name}" for name in (
        "pin.txt", "start.txt", "end.txt", "inventory.json", "configure.log",
        "configure.status", "build.log", "build.status", "binaries.sha256.txt",
        "ctest.log", "ctest-detail.log", "ctest.status",
    ))
directories = """
first historical-controls comparisons prototype-native first-candidate-qualification
final-qualification-setup-first final-native-clang final-native-gcc final-sibling-native
final-loan-native final-fault frozen-production-siblings loan-controls internal-review
""".split()
for name in ("fragment-profile", "final-fragment-profile"):
    entries.extend(f"{name}/{path.name}" for path in (origin / name).iterdir()
                   if path.suffix in {".pank", ".command", ".status", ".stdout", ".stderr", ".txt"})
assert len(set(entries)) == len(entries)
for name in entries:
    source = origin / name
    assert source.is_file() and not source.is_symlink(), name
    target = member / name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
for name in directories:
    source = origin / name
    assert source.is_dir() and not source.is_symlink(), name
    for path in source.rglob("*"):
        assert not path.is_symlink() and (path.is_dir() or path.is_file()), path
        if path.is_file():
            with path.open("rb") as stream:
                assert stream.read(4) != b"\x7fELF", path
    shutil.copytree(source, member / name)
files = [path for path in member.rglob("*") if path.is_file()]
largest = max(files, key=lambda path: path.stat().st_size)
print(f"{len(files)} members, {sum(path.stat().st_size for path in files)} bytes")
print(f"largest {largest.relative_to(member)}, {largest.stat().st_size} bytes")
