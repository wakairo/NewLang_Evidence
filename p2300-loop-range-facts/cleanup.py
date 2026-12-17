from pathlib import Path
import shutil
import sys

directory = Path("/workspace/scratch/p2300")
shapes = {
    "evidence-stage", "evidence-restore", "build-address", "build-undefined", "build-base",
}
# A recorded individual GET of the restoration receipt is required here.
assert (directory / "archive-restore-issue.json").is_file()
assert (directory / "archive-manifest.txt").read_bytes() == (
    directory / "archive-restore-verified.txt").read_bytes()
assert (directory / "archive-FIRST-verified.txt").is_file()
for name in sys.argv[1:]:
    assert name in shapes, name
    path = directory / name
    assert path.is_dir() and not path.is_symlink() and path.resolve() == path, path
    count = sum(1 for entry in path.rglob("*") if not entry.is_dir())
    shutil.rmtree(path)
    print(f"{count} files {path}")
