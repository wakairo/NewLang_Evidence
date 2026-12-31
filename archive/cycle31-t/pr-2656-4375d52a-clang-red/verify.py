"""Recheck the archived first Clang failure for the older #2656 revision."""
from hashlib import sha256
import json
from pathlib import Path
import sys


root = Path(sys.argv[1])
members = {"SHA256SUMS.tsv"}
for row in (root/"SHA256SUMS.tsv").read_text().splitlines():
    name,size,digest = row.split("\t")
    assert Path(name).name == name
    data = (root/name).read_bytes()
    assert len(data) == int(size) and sha256(data).hexdigest() == digest
    members.add(name)
assert {member.name for member in root.iterdir()} == members
record = json.loads((root/"ci-observation.json").read_text())
worker = record["failed_job"]
log = json.loads((root/"job-log-excerpts.json").read_text())
assert (worker["id"],worker["run_id"],worker["run_attempt"],worker["conclusion"]) == (
    163752149462,52893847539,1,"failure")
assert (worker["head_sha"],log["checkout"]) == (record["head"],record["actual_checkouts"][0]["checkout"])
assert log["scope_excerpt"][0].endswith("Required CTest scope = Full")
assert all(row.endswith("NEWLANG_TEST_PREFIXES: []") for row in log["prefix_excerpt"])
assert any("src/semantic_check.c:145:15: error: code should be clang-formatted" in row for row in log["original_diagnostics"])
steps = {step["name"]:step["conclusion"] for step in worker["steps"]}
assert steps["Check C formatting and provide exact pinned-formatter correction"] == "failure"
assert steps["Configure, build, and test"] == "skipped"
print(json.dumps({"verified_files":len(members),"job_id":worker["id"],"observed_result":"failure",
                  "classification":"formatting","ctest":"skipped"}))
