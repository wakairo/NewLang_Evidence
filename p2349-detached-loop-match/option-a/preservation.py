from pathlib import Path
import json
import subprocess
import sys
p = Path(__file__).parent
tag, compiler = sys.argv[1:3]
out = p / tag
out.mkdir(exist_ok=False)
for name in sys.argv[3:]:
    source = p / (name + ".nl")
    target = out / (name + ".named.c")
    sentinel = b"existing\x00C17 target\n"
    target.write_bytes(sentinel)
    before = target.stat()
    command = [compiler, "--emit-c17-to", str(target), str(source)]
    existing = subprocess.run(command, capture_output=True, timeout=20)
    after = target.stat()
    assert target.read_bytes() == sentinel
    assert (before.st_ino, before.st_mtime_ns, before.st_mode) == (
        after.st_ino, after.st_mtime_ns, after.st_mode)
    target.unlink()
    missing = subprocess.run(command, capture_output=True, timeout=20)
    assert not target.exists()
    assert not existing.stdout and not missing.stdout
    assert existing.returncode != 0 and missing.returncode == existing.returncode
    (out / (name + ".existing.stderr")).write_bytes(existing.stderr)
    (out / (name + ".missing.stderr")).write_bytes(missing.stderr)
    print(json.dumps({"case": name, "exit": existing.returncode, "existing_untouched": True,
                      "absent_untouched": True, "stdout_bytes": len(existing.stdout)}))
