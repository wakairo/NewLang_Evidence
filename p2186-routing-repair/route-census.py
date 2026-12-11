"""Compare the old and new entry layer on repository source fixtures."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

here = Path.cwd()
tree = here / "source"
old, new = (Path(binary).resolve() for binary in sys.argv[1:3])
pattern = re.compile(rb"\bfn\s+main\s*\(\s*\)\s*->\s*unit\b")
old_quantity = b"NewLang source-owned quantity"
inputs = []
for source in sorted((tree / "tests").rglob("*.nl")):
    relative = source.relative_to(tree)
    if relative.parts[1].startswith("r-"):
        continue
    body = source.read_bytes()
    if pattern.search(body) and b"if" in body:
        inputs.append((source, body))

def observed(compiler, source):
    run = subprocess.run([compiler, source], capture_output=True, timeout=30)
    return {
        "status": run.returncode,
        "output_sha256": hashlib.sha256(run.stdout).hexdigest(),
        "quantity_output": old_quantity in run.stdout,
        "diagnostic": run.stderr.decode(errors="replace").partition("\n")[0],
    }

def inspect(item):
    source, body = item
    first, current = (observed(compiler, source) for compiler in (old, new))
    if first == current:
        return None
    return {"source":str(source.relative_to(tree)),
            "source_sha256":hashlib.sha256(body).hexdigest(),
            "base":first, "candidate":current}

with ThreadPoolExecutor(max_workers=2) as pool:
    diffs = [result for result in pool.map(inspect, inputs) if result is not None]
print(json.dumps({"fixtures":len(inputs), "changes":diffs}, indent=2))
