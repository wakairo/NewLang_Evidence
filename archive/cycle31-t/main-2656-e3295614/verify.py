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
    expected_event = m["event_expected"]
    assert set(run_by_id) == {int(run_id) for run_id in m["workflow_ids"]}
    assert len(run_by_id) == 2
    for run in run_by_id.values():
        assert (run["status"],run["conclusion"],run["event"],run["head_sha"]) == ("completed","success",expected_event,m["head"])
        if expected_event == "push":
            assert run["head_branch"] == "main" and hs == {m["head"]}
    for spec in m["actual_checkouts"]:
        assert (spec["parents"],spec["tree"]) == (m["checkout_ref_parents"],m["tree"])
        assert spec["parents"] == [m["source_pr_base"],m["source_pr_head"]]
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
        if j["name"] in {"GCC","ASan a1"}:
            assert len(x["corpus_checks"]) == 1
            assert x["corpus_checks"][0].endswith(f"{m['tracked_nl_inputs']} inputs passed")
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
    if m.get("after_calls_pass_workers"):
        observed = {job["name"] for job in m["worker_jobs"]
            if any("p2557_after_calls.integration" in line and "Passed" in line
                   for line in xs[job["id"]]["focused_test_results"])}
        assert observed == set(m["after_calls_pass_workers"])
    for job in m["aggregate_jobs"]:
        original = xs[job["id"]]["aggregate_receipt"]
        receipt = json.loads("\n".join(["{",*original["receipt_excerpt"][1:]]))
        assert receipt == original["lane_results"]
        assert set(receipt) == LANES_BY_GATE[job["name"]]
        plan, = {row["outputs"]["plan"] for row in receipt.values()}
        assert re.fullmatch(r"[0-9a-f]{64}",plan)
        assert all(row["result"]=="success" and row["outputs"]["lane"]==lane for lane,row in receipt.items())
    if "initial-opened-production-scope.json" in expected_files:
        old = json.loads((root/"initial-opened-production-scope.json").read_text())
        assert {job["job_name"] for job in old} == {"Production f1","Production f2"}
        assert all(job["run_id"] in m["prelabel_runs_excluded"] and job["conclusion"] == "cancelled" for job in old)
        assert all(len(job["scope_excerpt"]) == 1 and job["scope_excerpt"][0].endswith("Required CTest scope = Full")
                   and job["prefix_excerpt"] and all(line.endswith("NEWLANG_TEST_PREFIXES: []") for line in job["prefix_excerpt"])
                   for job in old)
    if "premerge-optional-trial-asan.json" in expected_files:
        trial = json.loads((root/"premerge-optional-trial-asan.json").read_text())
        job = trial["job"]
        assert trial["required"] is False and trial["run_conclusion"] == "cancelled"
        assert (job["run_id"],job["id"],job["head_sha"],job["conclusion"]) == (
            52896693227,163761458495,m["source_pr_head"],"cancelled")
        assert job["id"] not in job_by_id and job["steps"][0]["conclusion"] == "cancelled"
        excerpts = trial["original_log_excerpts"]
        assert trial["selected_ctests"] == {"passed":750,"total":750}
        assert any(line.endswith("100% tests passed, 0 tests failed out of 750") for line in excerpts)
        assert excerpts[-1].endswith("##[error]The operation was canceled.")
    print(json.dumps({"verified_files":len(expected_files),"required_checks":8,"physical_jobs":16,
                      "full_workers":11,"verified_aggregate_jobs":5,"actual_checkouts":dict(checkout_counts)}))


if __name__ == "__main__":
    main()
