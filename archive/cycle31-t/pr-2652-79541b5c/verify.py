"""Replay the archived Full CI check without GitHub credentials."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys


LANES_BY_GATE = {
    "ASan Heavy": {"a1", "a2", "a3", "a4"},
    "ASan Light A": {"a1", "a2", "a3", "a4"},
    "ASan Light B": {"a1", "a2", "a3", "a4"},
    "UBSan": {"u1", "u2"},
    "Production CHECK + C17/native reference (NO LLVM; PARTIAL)": {"f1", "f2"},
}


def main():
    root = Path(sys.argv[1])
    expected_files = {"SHA256SUMS.tsv"}
    for row in (root/"SHA256SUMS.tsv").read_text().splitlines():
        name, size, expected = row.split("\t")
        assert re.fullmatch(r'[a-zA-Z0-9_.-]+',name)
        file = root/name
        assert file.is_file() and not file.is_symlink()
        content = file.read_bytes()
        assert len(content) == int(size) and sha256(content).hexdigest() == expected
        expected_files.add(name)
    assert {p.name for p in root.iterdir()} == expected_files
    m = json.loads((root/"ci-observation.json").read_text())
    xs = {x["job_id"]:x for x in json.loads((root/"job-log-excerpts.json").read_text())}
    hs = {c["checkout"] for c in m["actual_checkouts"]}
    expected_checkouts = {c["checkout"]:c["workers"] for c in m["actual_checkouts"]}
    job_by_id = {j["id"]:j for j in m["worker_jobs"]+m["aggregate_jobs"]}
    assert len(job_by_id) == len(xs) == 16 and set(xs) == set(job_by_id)
    run_by_id = {run["id"]:run for run in m["runs"]}
    assert set(run_by_id) == {52889315092,52889314964}
    assert m["prelabel_runs_excluded"] == [52888869683,52888869621]
    for run in run_by_id.values():
        assert (run["status"],run["conclusion"],run["event"],run["head_sha"]) == ("completed","success","pull_request",m["head"])
    for spec in m["actual_checkouts"]:
        assert (spec["parents"],spec["tree"]) == ([m["live_main"],m["head"]],m["tree"])
    assert len(m["worker_jobs"]) == 11 and len(m["aggregate_jobs"]) == 5
    for job_id, job in job_by_id.items():
        assert (job["status"],job["conclusion"],job["run_attempt"]) == (
            "completed","success",run_by_id[job["run_id"]]["run_attempt"])
        assert job["head_sha"] == m["head"]
        assert (xs[job_id]["job_name"],xs[job_id]["run_id"]) == (job["name"],job["run_id"])
    assert len(m["required_checks"]) == 8
    assert {check["name"] for check in m["required_checks"]} == {
        row["context"] for rule in m["registered_rules"] for row in rule["parameters"]["required_status_checks"]}
    for check in m["required_checks"]:
        assert (check["app_id"],check["head_sha"],check["status"],check["conclusion"],check["in_full_runs"]) == (
            15368,m["head"],"completed","success",True)
        assert job_by_id[check["id"]]["name"] == check["name"]
    checkout_counts = Counter()
    for j in m["worker_jobs"]:
        x = xs[j["id"]]
        checkout = x["checkout"]
        checkout_counts[checkout] += 1
        assert checkout in hs
        assert f' {checkout}' in x["checkout_excerpt"][-1]
        assert len(x["scope_excerpt"]) == 1 and x["scope_excerpt"][0].endswith("Required CTest scope = Full")
        assert x["prefix_excerpt"] and all(line.endswith("NEWLANG_TEST_PREFIXES: []") for line in x["prefix_excerpt"])
        assert x["scope_env"] and all(line.endswith("NEWLANG_TEST_SCOPE: Full") for line in x["scope_env"])
        assert x["ctest_summary"] and all(re.search(r'\b100% tests passed, 0 tests failed out of [1-9][0-9]*$',l)
                                          for l in x["ctest_summary"])
    assert dict(checkout_counts)==expected_checkouts
    for family,count in m["verified_partition_test_counts"].items():
        partitions = [xs[job["id"]] for job in m["worker_jobs"] if job["name"].startswith(f"{family} ")]
        assert all(partition["selection_totals"][-1].endswith(f"Full: {count} of {count} registered tests")
                   for partition in partitions)
        assert sum(int(partition["ctest_summary"][-1].rsplit(" ",1)[1]) for partition in partitions) == count
    holding_passed = {job["name"] for job in m["worker_jobs"]
        if any("p2557_holding.integration" in line and "Passed" in line
               for line in xs[job["id"]]["focused_test_results"])}
    assert holding_passed == set(m["holding_pass_workers"])
    assert any(name.startswith("ASan ") for name in holding_passed)
    for job in m["aggregate_jobs"]:
        original = xs[job["id"]]["aggregate_receipt"]
        receipt = json.loads("\n".join(["{",*original["receipt_excerpt"][1:]]))
        assert receipt == original["lane_results"]
        assert set(receipt) == LANES_BY_GATE[job["name"]]
        plan, = {row["outputs"]["plan"] for row in receipt.values()}
        assert re.fullmatch(r"[0-9a-f]{64}",plan)
        assert all(row["result"]=="success" and row["outputs"]["lane"]==lane for lane,row in receipt.items())
    print(json.dumps({"verified_files":len(expected_files),"required_checks":8,"physical_jobs":16,
                      "full_workers":11,"verified_aggregate_jobs":5,"actual_checkouts":dict(checkout_counts)}))


if __name__ == "__main__":
    main()
