from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import sys

root = Path(sys.argv[1])
previous = Path(sys.argv[2])
current = Path(sys.argv[3])
control = json.loads((root / "product-world-overlap/classification.json").read_bytes())


def invoke(executable, source, *, check=False):
    args = [executable, "--check", source] if check else [executable, source]
    result = subprocess.run(args, capture_output=True, timeout=45)
    return result.returncode, result.stdout, result.stderr


def observe(row):
    source = row["source"]
    assert hashlib.sha256(Path(source).read_bytes()).hexdigest() == row["source_sha256"]
    old_check, new_check = (invoke(driver, source, check=True) for driver in (previous, current))
    assert old_check == new_check, (source, old_check, new_check)
    before, after = (invoke(driver, source) for driver in (previous, current))
    assert (before[0], after[0]) == (row["previous"], row["current"]), (source, before, after)
    if before[0] == after[0] != 0:
        assert before == after and not after[1], (source, before, after)
    sums = tuple(hashlib.sha256(result[1]).hexdigest() for result in (before, after))
    if "previous_sha" in row:
        assert sums == (row["previous_sha"], row["current_sha"]), source
    elif before[0] == after[0] == 0:
        assert before == after, source
    return {**row, "check_status": new_check[0], "check_preserved": True,
            "old_c_sha256": sums[0], "new_c_sha256": sums[1],
            "existing_refusal_preserved": before == after if after[0] else None}


with ThreadPoolExecutor(2) as workers:
    observations = list(workers.map(observe, control))
counts = Counter((r["previous"], r["current"]) for r in observations)
print("Exact phase counts", counts)
print("Exact CHECK incl. diagnostics preserved", len(observations))
print("Exact staged C17 refusals preserved", sum(r["existing_refusal_preserved"] is True for r in observations))
print("Changed old successful C bytes", sum("previous_sha" in r for r in observations))
(root / "exact-source-audit.json").write_text(json.dumps(observations, indent=2) + "\n")
