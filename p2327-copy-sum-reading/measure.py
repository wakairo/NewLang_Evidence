from pathlib import Path
import hashlib
import json
import subprocess
import sys

root = Path(__file__).resolve().parent
compiler, stage = Path(sys.argv[1]).resolve(), sys.argv[2]
d = root / "raw" / stage
d.mkdir(exist_ok=False)
all_results = {}
sentinel = b"/* original output */\n"
for src in sorted((root / "first").glob("*.nl")):
    old = d / (src.stem + ".old.c")
    empty = d / (src.stem + ".new.c")
    old.write_bytes(sentinel)
    before = old.stat()
    runs = {}
    for name, options in {
        "check": ["--check"], "c17": [],
        "named": ["--emit-c17-to", old], "absent": ["--emit-c17-to", empty],
    }.items():
        p = subprocess.run([compiler, *options, src], capture_output=True, timeout=60)
        stem = f"{src.stem}.{name}"
        (d / (stem + ".stdout")).write_bytes(p.stdout)
        (d / (stem + ".stderr")).write_bytes(p.stderr)
        runs[name] = [p.returncode, len(p.stdout), p.stderr.decode().splitlines()[:1]]
    after = old.stat()
    runs["preserved"] = old.read_bytes() == sentinel and (before.st_ino, before.st_mtime_ns) == (after.st_ino, after.st_mtime_ns)
    runs["absent_preserved"] = not empty.exists()
    runs["sha256"] = hashlib.sha256(src.read_bytes()).hexdigest()
    runs["bytes"] = src.stat().st_size
    all_results[src.stem] = runs
    print(src.stem, runs['bytes'], runs["check"], runs["c17"], runs["preserved"])
(d / "results.json").write_text(json.dumps(all_results, indent=2) + "\n")
