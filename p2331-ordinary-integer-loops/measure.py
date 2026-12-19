from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
compiler, stage = Path(sys.argv[1]).resolve(), sys.argv[2]
out = root / "raw" / stage
out.mkdir()
records = {}
for source in sorted((root / "first").glob("*.nl")):
    name = source.stem
    prior = out / f"{name}.old.c"
    absent = out / f"{name}.absent.c"
    sentinel = b"/* prior output */\n"
    prior.write_bytes(sentinel)
    before = prior.stat()
    data = {"bytes": source.stat().st_size, "sha256": sha256(source.read_bytes()).hexdigest()}
    for mode, options in (("check", ["--check"]), ("emit", []),
                          ("named", ["--emit-c17-to", prior]),
                          ("absent", ["--emit-c17-to", absent])):
        result = subprocess.run([compiler, *options, source], capture_output=True, timeout=90)
        (out / f"{name}.{mode}.stdout").write_bytes(result.stdout)
        (out / f"{name}.{mode}.stderr").write_bytes(result.stderr)
        data[mode] = [result.returncode, len(result.stdout),
                      result.stderr.decode().splitlines()[:1]]
    after = prior.stat()
    data["no_clobber"] = (prior.read_bytes() == sentinel and
                          before.st_ino == after.st_ino and
                          before.st_mtime_ns == after.st_mtime_ns and
                          not absent.exists())
    records[name] = data
    print(name, "CHECK", data["check"], "C17", data["emit"][:2])
(out / "results.json").write_text(json.dumps(records, indent=2) + "\n")
