from pathlib import Path
import hashlib
import json
import subprocess
import sys

home = Path(__file__).resolve().parent
compiler = Path(sys.argv[1]).resolve()
raw = home / "raw" / sys.argv[2]
raw.mkdir(exist_ok=True)
data = {}
for source in sorted((home / "first").glob("*.nl")):
    target = raw / (source.stem + ".named.c")
    target.write_bytes(b"/* original artifact */\n")
    before = target.stat()
    results = {}
    for mode, options in {"CHECK": [], "C17": [], "named": ["--emit-c17-to", str(target)]}.items():
        if mode == "CHECK":
            options = ["--check"]
        cmd = [compiler, *options, source]
        p = subprocess.run(cmd, capture_output=True, timeout=60)
        prefix = raw / f"{source.stem}.{mode}"
        prefix.with_suffix(prefix.suffix + ".stdout").write_bytes(p.stdout)
        prefix.with_suffix(prefix.suffix + ".stderr").write_bytes(p.stderr)
        result = [p.returncode, len(p.stdout), p.stderr.decode().splitlines()[:1]]
        results[mode] = result
    after = target.stat()
    results["preserved"] = (
        target.read_bytes() == b"/* original artifact */\n" and
        (before.st_ino, before.st_mtime_ns) == (after.st_ino, after.st_mtime_ns))
    results["sha256"] = hashlib.sha256(source.read_bytes()).hexdigest()
    results["bytes"] = source.stat().st_size
    data[source.stem] = results
(raw / "results.json").write_text(json.dumps(data, indent=2) + "\n")
for name, result in data.items():
    print(name, result["bytes"], result["CHECK"], result["C17"], result["preserved"])
