import json
from pathlib import Path
import re
import shutil
import sys

root = Path(__file__).resolve().parent
build = Path("/workspace/scratch/p2290/build")
prior = Path("/workspace/scratch/p2297-candidate-chain")
assert json.loads((root / "baseline-capacity-receipt.json").read_text())["id"] == 7770331344
assert (prior / "archive-restore-verified.txt").read_bytes() == (prior / "archive-manifest.txt").read_bytes()
assert (root / "final-ctest.status").read_text().strip() == "0"
assert "1549 passed, 1549 in final CTest inventory" in (root / "final-ctest-audit.txt").read_text()
tests = json.loads((root / "final-ctest-inventory.json").read_text())["tests"]
test_outputs = {Path(arg): test["name"] for test in tests for arg in test["command"]
                if arg.startswith(str(build) + "/")}
paths = set()
for line in (prior / "final-cleanup-removed.txt").read_text().splitlines():
    count, raw = line.split(maxsplit=1)
    path = Path(raw)
    if (count.isdecimal() and path.parent == build and path in test_outputs
            and re.fullmatch(r"p[0-9][0-9A-Za-z_.-]+", path.name)
            and not path.name.startswith(("p1227", "p1117", "p605", "p634"))
            and path.is_dir() and not path.is_symlink() and path.resolve() == path):
        paths.add(path)

data = []
for path in paths:
    items = tuple(path.rglob("*"))
    if any(one.is_symlink() or not (one.is_dir() or one.is_file()) for one in items):
        continue
    data.append((len(items), sum(one.stat().st_size for one in items if one.is_file()), path))
remaining = 17000
for count, size, path in sorted(data, reverse=True):
    print(f"{count} files and directories\t{size} B\t{test_outputs[path]}\t{path}", flush=True)
    if sys.argv[1:] == ["--apply"]:
        shutil.rmtree(path)
    remaining -= count
    if remaining <= 0:
        break
print(f"Selected {17000 - remaining} regenerable entries")
assert remaining <= 0
