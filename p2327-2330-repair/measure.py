"""Capture the fixed repair source observations without editing the oracle."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

directory = Path(__file__).resolve().parent
compiler, stage = Path(sys.argv[1]).resolve(), sys.argv[2]
raw = directory / "raw" / stage
raw.mkdir()
state = {}
sentinel = b"/* preexisting output */\n"
for source in sorted((directory / "first").glob("*.nl")):
    old = raw / f"{source.stem}.old.c"
    absent = raw / f"{source.stem}.absent.c"
    old.write_bytes(sentinel)
    initial = old.stat()
    row = {"sha256": sha256(source.read_bytes()).hexdigest(), "bytes": source.stat().st_size}
    for mode, options in (("check", ["--check"]), ("emit", []),
                          ("named", ["--emit-c17-to", old]),
                          ("absent", ["--emit-c17-to", absent])):
        capture = subprocess.run([compiler, *options, source], capture_output=True, timeout=90)
        stem = f"{source.stem}.{mode}"
        (raw / f"{stem}.stdout").write_bytes(capture.stdout)
        (raw / f"{stem}.stderr").write_bytes(capture.stderr)
        row[mode] = [capture.returncode, len(capture.stdout),
                     capture.stderr.decode().splitlines()[:1]]
    after = old.stat()
    row["prior_file_preserved"] = (old.read_bytes() == sentinel and
                                    initial.st_ino == after.st_ino and
                                    initial.st_mtime_ns == after.st_mtime_ns)
    row["absent_file_preserved"] = not absent.exists()
    state[source.stem] = row
    print(source.stem, row["check"], row["emit"])
(raw / "results.json").write_text(json.dumps(state, indent=2) + "\n")
