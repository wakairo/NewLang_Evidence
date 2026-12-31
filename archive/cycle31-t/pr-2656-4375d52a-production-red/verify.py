"""Recheck the older PR 2656 Production failure and its original log excerpts."""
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
    163752149020,52893847572,1,"failure")
assert (worker["head_sha"],log["checkout"]) == (record["head"],record["actual_checkouts"][0]["checkout"])
assert log["scope_excerpt"][0].endswith("Required CTest scope = Full")
assert log["prefix_excerpt"] and all(row.endswith("NEWLANG_TEST_PREFIXES: []") for row in log["prefix_excerpt"])
diagnostics = "\n".join(log["original_diagnostics"])
assert "p2557_after_calls.integration (Failed)" in diagnostics
assert "two bools that are exchanged: exit 0, not 3" in diagnostics
assert "note[UNENTERED-ARM]" in diagnostics
assert log["ctest_summary"][-1].endswith("99% tests passed, 1 tests failed out of 740")
steps = {step["name"]:step["conclusion"] for step in worker["steps"]}
assert steps["Configure and build the actual Production frontend with GCC (no LLVM)"] == "success"
assert steps["Execute selected frontend/C17 CTests (NO LLVM; PARTIAL)"] == "failure"
print(json.dumps({"verified_files":len(members),"job_id":worker["id"],"observed_result":"failure",
                  "ctest_successful":739,"ctest_failed":1}))
