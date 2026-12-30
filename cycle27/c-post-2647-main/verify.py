"""Corroborate the cycle 27 main-push suites against their job logs and ruleset."""

from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile


HEAD = "0a4864c91a5b9d7176f55df9ffaa9de554be9e1d"
TREE = "d07f6bfa9ef59556487807dc7ac5a3ab8f6f06a4"
RUNS = (52693925381, 52693925438)
PARENTS = (
    "c7881021ab61c7154c15f9a3f8b850da4ad28a8e",
    "69cc052fc31968c01a4bb8beadd3fb9a7aa6d9f9",
)
EXPECTED_COUNTS = {
    "GCC": 1480, "GCC Release": 1480, "Clang": 1480,
    "ASan a1": 369, "ASan a2": 370, "ASan a3": 369, "ASan a4": 369,
    "UBSan u1": 737, "UBSan u2": 737,
    "Production f1": 739, "Production f2": 740,
}
PRODUCTION_GATE = "Production CHECK + C17/native reference (NO LLVM; PARTIAL)"
ASAN_GATES = ("ASan Heavy", "ASan Light A", "ASan Light B")
EXPECTED_LANES = {name: ["a1", "a2", "a3", "a4"] for name in ASAN_GATES}
EXPECTED_LANES.update({"UBSan": ["u1", "u2"], PRODUCTION_GATE: ["f1", "f2"]})
TEST_SUMMARY = re.compile(r"100% tests passed, 0 tests failed out of ([1-9][0-9]*)$")
FOCUS = ("p2557_holding.integration", "p2011_composed_post_loan_readonly_result_use.integration",
         "p2468_affine_sums.integration")

source = Path(sys.argv[1])
target = Path(sys.argv[2])


def load(name):
    return json.loads((source / name).read_text())


def passed_step(job, name):
    result, = [step for step in job["steps"] if step["name"] == name]
    assert (result["status"], result["conclusion"]) == ("completed", "success")
    return {key: result[key] for key in ("name", "conclusion", "started_at", "completed_at")}


def inspect_worker(job, text):
    name = job["name"]
    lines = text.splitlines()
    checkout_index, = [i for i, line in enumerate(lines) if line.endswith("git log -1 --format=%H")]
    checkout = lines[checkout_index + 1]
    assert checkout.split()[-1] == HEAD, (name, checkout)
    scope, = [line for line in lines if "Required CTest scope = " in line]
    assert scope.endswith("Required CTest scope = Full"), (name, scope)
    prefixes = [line for line in lines if "NEWLANG_TEST_PREFIXES:" in line]
    assert prefixes and all(line.endswith("NEWLANG_TEST_PREFIXES: []") for line in prefixes), name
    summary = [line for line in lines if TEST_SUMMARY.search(line)]
    assert int(TEST_SUMMARY.search(summary[-1]).group(1)) == EXPECTED_COUNTS[name], name
    corpus = [line for line in lines if "CLI exit and first diagnostic:" in line]
    if name in ("GCC", "ASan a1"):
        assert len(corpus) == 1 and corpus[0].endswith("3042 inputs passed"), name
    is_production = name.startswith("Production ")
    worker_step = ("Execute selected frontend/C17 CTests (NO LLVM; PARTIAL)"
                   if is_production else "Configure, build, and test")
    checkout_step = ("Check out source without persisted credentials" if is_production
                     else "Run actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683")
    focused = [line for line in lines if any(test in line for test in FOCUS) and
               "Passed" in line and re.search(r"/[0-9]+ Test +#", line)]
    return {
        "checkout": checkout,
        "scope": scope,
        "prefixes": prefixes[0],
        "checkout_step": passed_step(job, checkout_step),
        "scope_step": passed_step(job, "Determine required CTest scope"),
        "test_step": passed_step(job, worker_step),
        "ctest_summaries": summary,
        "corpus": corpus,
        "focused": focused,
    }


def inspect_gate(job, text):
    name = job["name"]
    fragment, = re.findall(r"(?m)^\S+ +EXPECTED: (.*)$", text)
    lanes = fragment.split()
    assert lanes == EXPECTED_LANES[name], name
    marker, = re.finditer(r"(?m)^\S+ +RESULTS: ", text)
    payload, _ = json.JSONDecoder().raw_decode(text, marker.end())
    assert list(payload) == lanes, name
    plans = set()
    for lane, receipt in payload.items():
        assert receipt["result"] == "success" and receipt["outputs"]["lane"] == lane, name
        plans.add(receipt["outputs"]["plan"])
    plan, = plans
    assert re.fullmatch(r"[a-f0-9]{64}", plan), name
    return {"step": passed_step(job, "Require every shard to pass the same partition"),
            "partition": plan, "receipts": payload}


def main():
    checkout = load("checkout.json")
    assert (checkout["sha"], checkout["tree"]["sha"], tuple(p["sha"] for p in checkout["parents"])) == (
        HEAD, TREE, PARENTS)

    rule, = [r["parameters"] for r in load("rules.json") if r["type"] == "required_status_checks"]
    assert rule["strict_required_status_checks_policy"]
    required = {r["context"]: r["integration_id"] for r in rule["required_status_checks"]}
    assert len(required) == 8 and set(required.values()) == {15368}
    checks = {c["name"]: c for c in load("checks.json")["check_runs"] if c["name"] in required}
    assert checks.keys() == required.keys()

    runs = []
    all_jobs = {}
    for run_id in RUNS:
        run = load(f"run-{run_id}.json")
        assert (run["id"], run["head_sha"], run["head_branch"], run["event"], run["run_attempt"],
                run["status"], run["conclusion"]) == (run_id, HEAD, "main", "push", 1, "completed", "success")
        archive = source / f"{run_id}.zip"
        jobs = []
        with ZipFile(archive) as bundle:
            for job in load(f"jobs-{run_id}.json")["jobs"]:
                name = job["name"]
                assert (job["run_id"], job["run_attempt"], job["head_sha"], job["status"], job["conclusion"]) == (
                    run_id, run["run_attempt"], HEAD, "completed", "success"), name
                assert name not in all_jobs
                suffix = "_" + name.replace("/", "_") + ".txt"
                member, = [item for item in bundle.namelist() if "/" not in item and item.endswith(suffix)]
                text = bundle.read(member).decode("utf-8")
                detail = (inspect_worker(job, text) if name in EXPECTED_COUNTS else inspect_gate(job, text))
                record = {key: job[key] for key in ("id", "name", "head_sha", "conclusion", "started_at", "completed_at")}
                jobs.append(record | detail)
                all_jobs[name] = job
        runs.append({key: run[key] for key in (
            "id", "name", "head_sha", "event", "conclusion", "run_attempt", "html_url", "created_at", "updated_at"
        )} | {"log_archive_sha256": sha256(archive.read_bytes()).hexdigest(), "jobs": jobs})

    assert set(all_jobs) == EXPECTED_COUNTS.keys() | EXPECTED_LANES.keys()
    required_records = []
    for name, app in required.items():
        check = checks[name]
        assert (check["id"], check["app"]["id"], check["head_sha"], check["status"], check["conclusion"]) == (
            all_jobs[name]["id"], app, HEAD, "completed", "success"), name
        required_records.append({key: check[key] for key in ("id", "name", "head_sha", "status", "conclusion")}
                                | {"app_id": app})

    records = [job for run in runs for job in run["jobs"]]
    dt = datetime.fromisoformat
    elapsed = (dt(max(job["completed_at"] for job in records)) -
               dt(min(run["created_at"] for run in runs))).total_seconds()
    runner = sum((dt(job["completed_at"]) - dt(job["started_at"])).total_seconds() for job in records)
    digest = {
        "head": HEAD, "tree": TREE, "parents": PARENTS,
        "runs": runs, "required_checks": required_records,
        "elapsed_seconds": int(elapsed), "runner_seconds": int(runner),
    }
    target.write_text(json.dumps(digest, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({
        "gate_successes": len(required_records), "job_successes": len(records),
        "checked_out_workers": sum("checkout" in job for job in records),
        "receipt_gates": sum("receipts" in job for job in records),
        "focused_jobs": {test: [job["name"] for job in records if any(
            test in line for line in job.get("focused", []))] for test in FOCUS},
        "elapsed_seconds": int(elapsed), "runner_seconds": int(runner),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
