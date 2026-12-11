from pathlib import Path
import hashlib
import json
import shutil
import stat
import sys

raw, staging = map(Path, sys.argv[1:])
cohort = staging / "p2177-single-ordinary-if"
cohort.mkdir(exist_ok=True)
receipt_files = (
    "final-candidate-pin.txt", "final-followup.diff", "final-pr.diff",
    "final-diff-sha256.txt", "frozen-identity.json", "preflight-remote-refs.txt",
    "old-pr-description.md", "exact-format.log", "exact-compiler.sha256",
    "exact-release-build.log", "exact-release-inventory.json",
    "exact-release-ctest.log", "exact-impact.py", "exact-impact.json",
    "exact-impact.log", "exact-address-build-final.log", "exact-address-ctest.log",
    "exact-undefined-build-final.log", "exact-undefined-ctest.log",
    "exact-address-compiler.sha256", "exact-undefined-compiler.sha256",
    "sanitizer-names.txt", "sanitizer-targets.txt", "exact-source-audit.py",
    "exact-source-audit.json", "exact-source-audit.log", "final-qualification.json",
    "verify-final-qualification.py", "cleanup-build-objects.txt",
    "exact-M-J-X-gcc.log", "exact-N-gcc.log", "exact-M-J-X-clang.log",
    "exact-N-clang.log", "exact-p990-clang.log", "exact-h-t-clang.log",
    "product-world-native-existing.log", "product-newly-supported-first.log",
    "compare_native.py", "classify.py", "old-entries.json", "first-overlap.log",
    "unsealed-world-trial.diff", "all-if-proof-class-trial.diff", "general-world-overlap.log",
    "general-world-ctest-first.log", "product-world-overlap.log", "general-world-native-existing.log",
    "world-trace.log", "world-trace-2.log", "migrated-ctest-first.log",
    "migrated-ctest-second.log", "migrated-ctest-third.log", "affected-cli-first.log",
    "product-focused-first.log", "product-focused-second.log", "product-focused-third.log",
    "exact-address-build.log", "exact-address-build-corrected.log",
)
scoped_raw = (
    "first-overlap", "general-world-overlap", "product-world-overlap",
    "release/p1632-native", "affected-cli-first",
)
allowed_suffixes = {".nl", ".c", ".json", ".stdout", ".stderr", ".status", ".log", ".txt"}


def copy(relative):
    source = raw / relative
    assert stat.S_ISREG(source.lstat().st_mode), relative
    destination = cohort / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, destination)


for relative in receipt_files:
    if (raw / relative).is_file():
        copy(relative)
for name in scoped_raw:
    for path in sorted((raw / name).rglob("*")):
        if path.is_file() and path.suffix in allowed_suffixes:
            copy(path.relative_to(raw))
copy(Path(__file__).name)

manifest = {}
manifest_path = cohort / "manifest.json"
for path in sorted(cohort.rglob("*")):
    if path.is_file() and path != manifest_path:
        content = path.read_bytes()
        manifest[path.relative_to(cohort).as_posix()] = {
            "bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()}
manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
print(len(manifest), sum(v["bytes"] for v in manifest.values()), hashlib.sha256(manifest_path.read_bytes()).hexdigest())
