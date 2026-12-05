"""Confirm a post-loan read with an interleaved discard is outside the slice."""
from pathlib import Path
import shlex
import subprocess
import sys

compiler, scratch, evidence = sys.argv[1:]
scratch, evidence = Path(scratch), Path(evidence)
source = str(Path(__file__).resolve().parent / "controls" / "interleaved-discard.nl")
existing, absent = scratch / "interleaved-existing.c", scratch / "interleaved-absent.c"
sentinel = b"previous complete translation\n"
existing.write_bytes(sentinel)
before = existing.stat()
for label, options in (
    ("check", ["--check"]),
    ("c17", []),
    ("named", ["--emit-c17-to", str(existing)]),
    ("absent", ["--emit-c17-to", str(absent)]),
):
    args = [compiler, *options, source]
    result = subprocess.run(args, capture_output=True, timeout=45)
    prefix = evidence / f"interleaved-discard.{label}"
    for suffix, data in (("stdout", result.stdout), ("stderr", result.stderr),
                         ("status", f"{result.returncode}\n".encode()),
                         ("command", (shlex.join(args) + "\n").encode())):
        Path(f"{prefix}.{suffix}").write_bytes(data)
    assert result.returncode == 3 and not result.stdout, result
    assert b"ARRAY4-FORM-UNSUPPORTED" in result.stderr, result
after = existing.stat()
assert existing.read_bytes() == sentinel and not absent.exists()
assert (before.st_ino, before.st_mtime_ns, before.st_ctime_ns) == (
    after.st_ino, after.st_mtime_ns, after.st_ctime_ns
)
print("interleaved named discard: SOURCE refusal; empty stdout and both output paths preserved")
