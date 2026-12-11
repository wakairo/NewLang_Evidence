from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import sys

stage = Path(sys.argv[1])
compiler = Path(sys.argv[2])
fixed = Path(sys.argv[3])
out = stage / sys.argv[4]
out.mkdir(exist_ok=True)
old = json.loads((stage / "old-entries.json").read_bytes())


def compare(row):
    path = row["source"]
    new = subprocess.run([compiler, path], capture_output=True, timeout=40)
    status = row["candidate"]
    snapshot = {key: row[key] for key in ("source", "source_sha256")}
    snapshot.update(previous=status, current=new.returncode)
    if status == new.returncode == 0:
        digest = hashlib.sha256(new.stdout).hexdigest()
        if digest == row["candidate_sha256"]:
            return snapshot
        snapshot.update(previous_sha=row["candidate_sha256"], current_sha=digest)
    elif status == new.returncode:
        return snapshot
    prev = subprocess.run([fixed, path], capture_output=True, timeout=40)
    assert prev.returncode == status
    snapshot["previous_stderr"] = prev.stderr.decode(errors="replace")
    snapshot["current_stderr"] = new.stderr.decode(errors="replace")
    item = out / path
    item.parent.mkdir(parents=True, exist_ok=True)
    item.write_bytes(Path(path).read_bytes())
    for name, result in (("previous", prev), ("current", new)):
        item.with_suffix(f".{name}.c").write_bytes(result.stdout)
    return snapshot


with ThreadPoolExecutor(3) as pool:
    rows = list(pool.map(compare, old))
(out / "classification.json").write_text(json.dumps(rows, indent=2) + "\n")
print("phases", Counter((r["previous"], r["current"]) for r in rows))
print("changed successful texts", sum("previous_sha" in r for r in rows))
for r in rows:
    if r["previous"] != r["current"]:
        print(r["source"], r["previous"], "->", r["current"], r.get("current_stderr", "")[:155])
