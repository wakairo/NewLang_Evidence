"""Record reached allocation failures on the actual CLI named-output path."""

import json
from pathlib import Path
import re
import subprocess
import sys


compiler, probe, specimen, destination = sys.argv[1:]
root = Path(destination)
root.mkdir()
output = root / "existing.c"


def run(name, *command):
    result = subprocess.run(command, capture_output=True, timeout=45)
    (root / f"{name}.json").write_text(json.dumps({"argv": command, "status": result.returncode}) + "\n")
    (root / f"{name}.stdout").write_bytes(result.stdout)
    (root / f"{name}.stderr").write_bytes(result.stderr)
    assert result.returncode == 0, result
    return result.stdout


def receipt(name, ordinal):
    result = run(name, probe, specimen, str(output), str(ordinal))
    match = re.search(rb"allocations=(\d+) fired=(\d+) cli-status=(-?\d+)", result)
    assert match, result
    return tuple(map(int, match.groups()))


expected = run("stdout", compiler, specimen)
count, fired, status = receipt("census", 0)
assert count > 8 and (fired, status) == (0, 0) and output.read_bytes() == expected
ordinals = sorted({1, 2, count // 2, *range(count - 5, count + 1)})
sentinel = b"P2146 leave this named output in place\n"
for ordinal in ordinals:
    output.write_bytes(sentinel)
    before = output.stat()
    _, fired, status = receipt(f"fault-{ordinal}", ordinal)
    after = output.stat()
    assert (fired, status) in ((1, 1), (1, 3)), (ordinal, fired, status)
    assert output.read_bytes() == sentinel
    assert (after.st_ino, after.st_mtime_ns, after.st_ctime_ns) == (
        before.st_ino, before.st_mtime_ns, before.st_ctime_ns,
    )
    assert all(path.suffix in {".c", ".json", ".stdout", ".stderr"} for path in root.iterdir())
run("healthy-retry", compiler, "--emit-c17-to", str(output), specimen)
assert output.read_bytes() == expected
print(f"{len(ordinals)} reached CLI OOM faults of {count} allocations; same file and healthy retry")
