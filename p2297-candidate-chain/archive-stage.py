from pathlib import Path
import shutil
import sys

workspace, cohort = (Path(path).resolve() for path in sys.argv[1:])
cohort.mkdir()
files = """
README.md toolchains.txt measure-cli.py source-identities.txt baseline-compilers.txt
archive-stage.py archive-and-restore.sh cleanup.py verify-evidence.py archive-preflight.txt
capacity-reclaim-before.txt capacity-reclaim-paths.txt capacity-reclaim-after.txt
old-pin.txt old-artifacts-verified.txt old-ci.json old.tsv main.tsv old-extended.tsv
prototype.tsv prototype-compiler.txt prototype-build.log prototype-build.status
prototype-native.log prototype-native.status final-format.log final-format.status
qualify-normal.sh qualify-san.sh qualify-san-undefined.sh qualify-native.sh qualify-address-isolated.sh
audit-ctest.py inventory-delta.py shard-plan.py shard-plan.txt
final-tree-pin.txt repair-full-index.diff pr-full-index.diff final-disk-start.txt
final-compiler-artifacts.sha256.txt final-build.log final-build.status
final-ctest-inventory.json final-ctest-audit.txt final-ctest.log final-ctest-start.txt final-ctest-end.txt final-ctest.status
native-compiler-verification.txt fixed-final.tsv inventory-delta.txt hosts-results.diff
final-native-gcc.log final-native-gcc.status final-native-gcc-start.txt
final-native-clang.log final-native-clang.status final-native-clang-start.txt
sanitizer-binaries.sha256.txt undefined-binaries-verified.txt
undefined-cleanup-before.txt undefined-cleanup-after.txt
address-binaries-verified.txt address-cleanup-before.txt address-cleanup-after.txt
address-ctest-first.log address-ctest-first.status address-ctest-detail-first.log address-ctest-failed-tests-first.log
address-start-first.txt address-end-first.txt address-start-recheck.txt address-end-recheck.txt
publish.sh pre-push-api.json pre-push-refs.txt push.log post-push-refs.txt
public-final-refs.txt public-pin.json public-ci.json synthetic-fetch.log synthetic-pin.txt
""".split()
for mode in ("address", "undefined"):
    files += [f"{mode}-{name}" for name in (
        "pin.txt", "start.txt", "end.txt", "inventory.json", "configure.log", "configure.status",
        "build.log", "build.status", "ctest.log", "ctest-detail.log", "ctest.status"
    )]
files += [f"fragment-probe/{name}" for name in (
    "inspect.c", "inspect.sha256.txt", "run.py", "build.sh", "observations.log", "observations.status"
)]
files += [f"asan-comparison/{name}" for name in (
    "prepare.py", "control.c", "build-commands.json", "hashes.txt", "build.log", "build.status",
    "isolated-environment.txt", "old.stdout", "old.stderr", "old.status", "old.secs",
    "candidate.stdout", "candidate.secs",
    "timer-setup.status", "timer-setup.stdout", "timer-setup.stderr",
)]
directories = """
cases comparisons final-native-gcc final-native-clang baseline-native
fragment-probe/cases final-fault constant-matrix compile-cost
""".split()
for name in files:
    source = workspace / name
    assert source.is_file() and not source.is_symlink(), name
    target = cohort / name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
for name in directories:
    source = workspace / name
    assert source.is_dir() and not source.is_symlink(), name
    assert all(not item.is_symlink() and (item.is_dir() or item.is_file())
               for item in source.rglob("*")), name
    shutil.copytree(source, cohort / name)
members = [item for item in cohort.rglob("*") if item.is_file()]
largest = max(members, key=lambda item: item.stat().st_size)
print(f"{len(members)} entries, {sum(item.stat().st_size for item in members)} bytes")
print(f"largest {largest.relative_to(cohort)}, {largest.stat().st_size} bytes")
