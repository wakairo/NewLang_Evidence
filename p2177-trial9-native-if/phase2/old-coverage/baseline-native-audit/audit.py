"""Compare emitted C on existing versioned ordinary-main fixtures."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys


out = Path(__file__).resolve().parent
base_sha = "ec18dc28ae091e325b02a24bcb035508ba17b39f"
base, candidate = map(Path, sys.argv[1:])
paths = subprocess.check_output(["git", "ls-tree", "-rz", "--name-only",
                                 base_sha, "--", "tests"]).decode().split("\0")
entry = re.compile(rb"\bfn\s+main\s*\(")
preview = {}

with (out / "rows.jsonl").open("w") as rows:
    for item in paths:
        if not item.endswith(".nl"):
            continue
        path = Path(item)
        source = path.read_bytes()
        if not entry.search(source):
            continue
        record = {"source": item, "source_sha256": hashlib.sha256(source).hexdigest()}
        results = [subprocess.run([cli, path], capture_output=True, timeout=45)
                   for cli in (base, candidate)]
        old, new = results
        record.update(base=old.returncode, candidate=new.returncode,
                      base_bytes=len(old.stdout), candidate_bytes=len(new.stdout),
                      base_sha256=hashlib.sha256(old.stdout).hexdigest(),
                      candidate_sha256=hashlib.sha256(new.stdout).hexdigest())
        rows.write(json.dumps(record) + "\n")
        if old.returncode == 0 and (new.returncode != 0 or old.stdout != new.stdout):
            index = len(preview)
            dest = out / f"old-success-{index:03}"
            dest.mkdir(exist_ok=True)
            (dest / "fixed.nl").write_bytes(source)
            for tag, result in zip(("base", "candidate"), results):
                (dest / f"{tag}.stdout").write_bytes(result.stdout)
                (dest / f"{tag}.stderr").write_bytes(result.stderr)
            preview[item] = record
        if old.returncode != new.returncode:
            print(f"{item} {old.returncode}->{new.returncode}", flush=True)

(out / "changed-previous-successes.json").write_text(json.dumps(preview, indent=2) + "\n")
print(f"previously successful byte/phase changes: {len(preview)}", flush=True)
