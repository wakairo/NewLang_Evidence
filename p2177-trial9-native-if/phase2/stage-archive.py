"""Stage only Track P2177 source receipts and raw observations."""
import hashlib
import json
from pathlib import Path
import shutil
import stat
import subprocess
import sys

stage=Path(sys.argv[1])
cohort=Path((stage/"archive-location").read_text().strip())/"p2177-trial9-native-if"
cohort.mkdir(exist_ok=True)
phase1=stage.parent/"p2177-phase1"
prefixes=(
    "r-first-p-local-5f72209", "r-first-adjacent", "r-three-fix",
    "r-native-three-fix", "old-c-byte-and-native", "format-token-check",
    "p1020-focused", "compat-first-failure", "actual-field-proof",
    "old-coverage", "x6-stage-file-limit", "release-final/p1592-native",
    "release-qualified/p1592-native",
)
suffixes={".json",".jsonl",".c",".stderr",".stdout",".status",".nl",".log",".py",".txt"}
logs=(
    "first-full-build.log","first-full-ctest.log","FIRST-probe.txt",
    "native-preview.py","native-preview-gcc-v2.log","native-preview-clang-v2.log",
    "pre-disclosure-rendering.diff","r-native-p.py","r-first.py",
    "r-first-p-local-5f72209.log","r-native-three-fix.log",
    "old-c-byte-and-native.log","first-fixed-full-build.log",
    "second-fixed-full-build.log","second-fixed-focused-ctest.log",
    "first-format-suggestions.patch","qualification-format-v2.log",
    "qualification-format-final.log","qualification-release-configure.log",
    "qualification-release-build.log","qualification-release-inventory.json",
    "qualification-release-first.log","sdk-smoke.log","t991-configure.log",
    "t991-executed.log","qualification-impact.json","qualification-impact.log",
    "impact-final.py","final-qualification.py","stage-archive.py","verify-archive.py","final-asan-build.log","final-asan-ctest.log",
    "asan-configure.log","final-ubsan-build.log","final-ubsan-ctest.log",
    "ubsan-configure.log","final-M-and-J-clang23.log","final-N-clang23.log",
    "release-binary-before-format.txt","release-binary-after-format.txt",
    "exact-formatted-build.log", "qualification-format-exact.log",
    "release-final-configure.log","release-final-build.log","release-final-inventory.json",
    "release-final-ctest.log","asan-exact-build.log","asan-exact-ctest.log",
    "ubsan-exact-build.log","ubsan-exact-ctest.log","exact-M-and-J-clang23.log",
    "exact-N-clang23.log","exact-byte-and-P990-receipt.json","clang-exact-compiler.sha256",
    "p990-current-p1020-first.log","p1359-loop-retest.log","p1359-loop-retest.status",
    "p1364-loop-retest.log","p1364-loop-retest.status","bare-unit-final.status",
    "bare-unit-final.stdout","bare-unit-final.stderr","M-and-J-quick-provisional.log",
    "superseded-release-stop.txt", "final-receipt.json", "scope-audit.md",
    "release-qualified-configure.log", "release-qualified-build.log",
    "release-qualified-inventory.json", "release-qualified-binary-sha256.txt",
    "release-qualified-legacy-first.log", "release-qualified-legacy.log", "release-qualified-ctest.log",
    "release-qualified-format.log", "asan-qualified-build.log",
    "asan-qualified-ctest.log", "ubsan-qualified-build.log",
    "ubsan-qualified-ctest.log", "final-impact-execution.json",
    "final-full-index.diff", "final-pin.txt", "cleanup-receipt.txt",
)

def copy(src,dst):
    assert stat.S_ISREG(src.lstat().st_mode), str(src)
    dst.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src,dst)

for path in phase1.rglob("*"):
    if path.is_file():
        copy(path,cohort/"phase1"/path.relative_to(phase1))
for prefix in prefixes:
    parent=stage/prefix
    for path in parent.rglob("*"):
        if path.is_file() and path.suffix in suffixes:
            copy(path,cohort/"phase2"/path.relative_to(stage))
for label in logs:
    path=stage/label
    if path.is_file():
        copy(path,cohort/"phase2"/label)

def git(*args):
    return subprocess.check_output(["git",*args],text=True).strip()

base="ec18dc28ae091e325b02a24bcb035508ba17b39f"
head,tree,parents=git("show","-s","--format=%H %T %P","HEAD").split(maxsplit=2)
fixed={
    "issue": "https://github.com/wakairo/NewLang_Compiler/issues/2177",
    "candidate_head":head,"candidate_tree":tree,"ordered_parents":parents.split(),
    "base":base,"commits":git("rev-list","--reverse",base+"..HEAD").splitlines(),
    "r_corpus":"51daafb81026f24459ba789dda5f5d1d6880ca7c",
    "first_p_public_receipts":[7551763788,7552392728,7552522141,7552651570,7552838004,7553068004,7553361898,7579519880],
}
(cohort/"identity.json").write_text(json.dumps(fixed,indent=2)+"\n")
manifest={}
for path in sorted(cohort.rglob("*")):
    if not path.is_file() or path==cohort/"manifest.json":
        continue
    data=path.read_bytes()
    manifest[path.relative_to(cohort).as_posix()]={"bytes":len(data),
                                                  "sha256":hashlib.sha256(data).hexdigest()}
(cohort/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
print(str(cohort),len(manifest),sum(v["bytes"] for v in manifest.values()),
      max(v["bytes"] for v in manifest.values()),
      hashlib.sha256((cohort/"manifest.json").read_bytes()).hexdigest())
