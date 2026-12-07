"""Check P605 mixed-source refusals with an existing and an absent output."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

compiler = Path(sys.argv[1])
inputs = Path(sys.argv[2])


def identity(path):
    info = path.stat()
    return (info.st_dev, info.st_ino, info.st_size, info.st_mode,
            info.st_mtime_ns, info.st_ctime_ns, hashlib.sha256(path.read_bytes()).hexdigest())


frozen = json.loads((inputs / "mixed-frozen.json").read_bytes())
with tempfile.TemporaryDirectory(prefix="p2163-no-clobber-") as directory:
    root = Path(directory)
    present = root / "preserve.c"
    absent = root / "absent.c"
    present.write_bytes(b"/* P2163 sentinel output */\n")
    original = identity(present)
    for name, case in frozen["cases"].items():
        path = inputs / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == case["sha256"]
        for output in (present, absent):
            command = [str(compiler), "--emit-c17-to", str(output), str(path)]
            result = subprocess.run(command, capture_output=True, text=True, check=False)
            assert result.returncode == case["cli"] and not result.stdout, result
            assert "error(unsupported)" in result.stderr or "error(syntax)" in result.stderr, result
            assert identity(present) == original and sorted(root.iterdir()) == [present]
            print(json.dumps({"source": name, "output": output.name, "exit": result.returncode,
                              "stdout": result.stdout, "stderr": result.stderr,
                              "named_file_and_directory": "unchanged", "command": command}))

