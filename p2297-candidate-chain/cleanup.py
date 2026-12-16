from pathlib import Path
import re
import shutil
import subprocess

workspace = Path(__file__).resolve().parent
build = Path("/workspace/scratch/p2290/build")
prior = Path("/workspace/scratch/p2297-slot-repair/final-cleanup-removed.txt")
assert (workspace / "archive-restore-issue.txt").read_text().strip().startswith(
    "https://github.com/wakairo/NewLang_Compiler/issues/2297#issuecomment-"
)
assert (workspace / "archive-manifest.txt").read_bytes() == (
    workspace / "archive-restore-verified.txt"
).read_bytes()
assert (workspace / "final-ctest.status").read_text().strip() == "0"

cache = set()
for line in prior.read_text().splitlines():
    label, _, name = line.split(maxsplit=2)
    path = Path(name)
    if (label == "regenerable" and path.parent == build
            and re.fullmatch(r"p[0-9][0-9A-Za-z_.-]+", path.name)
            and path.name != "p1117-current"):
        cache.add(path)
directories = [workspace / name for name in (
    "prototype-native", "comparisons", "final-native-gcc", "final-native-clang",
    "final-fault", "baseline-native", "constant-matrix/cases", "fragment-probe/cases",
    "evidence-stage", "evidence-restore",
)] + sorted(cache)

for path in directories:
    if not path.exists():
        continue
    assert path.is_dir() and not path.is_symlink() and path.resolve() == path, path
    count = sum(1 for _ in path.rglob("*"))
    print(count, path, flush=True)
    shutil.rmtree(path)

for name in ("fragment-probe/inspect", "asan-comparison/control.c.o", "asan-comparison/libnewlang_semantic.a", "asan-comparison/newlangc", "asan-comparison/p2227_observe"):
    file = workspace / name
    if file.exists():
        assert file.is_file() and not file.is_symlink(), file
        print(file.stat().st_size, "bytes", file, flush=True)
        file.unlink()
