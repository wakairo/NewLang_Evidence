"""Compare the frozen sources and all measured phases at the pinned repair."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys

study = Path(sys.argv[1]).resolve()
candidate = study / "candidate"
original = study.parent / "first"
published = study.parent / "final"
BASE = "71c636b15a073033ae8ac16374ff01504a354331"
OLD = "f6c68e6da9ab41116391de5cee1e251c3371a119"
NEW = "1586cb907437986637ff2b163d7678b305733917"


def contents(path):
    return path.read_bytes()


def digest(path):
    return sha256(contents(path)).hexdigest()


def records(path):
    return json.loads(path.read_text())


def compare(oracle_dir, previous_dir, final_dir, unsupported=None):
    oracle = records(oracle_dir / "oracle.json")
    old = records(previous_dir / "summary.json")
    new = records(final_dir / "summary.json")
    counts = Counter()
    report = []
    for row, before, after in zip(oracle, old, new, strict=True):
        name, expected = row["id"], row["expected"]
        assert name == before["id"] == after["id"]
        assert expected == before["oracle"] == after["oracle"]
        assert row["sha256"] == before["source_sha256"] == after["source_sha256"]
        assert {digest(folder / name / "source.pank") for folder in (previous_dir, final_dir)} == {
            row["sha256"]
        }
        old_phases, phases = before["stages"], after["stages"]
        assert {stage: result["status"] for stage, result in phases.items()} == {
            stage: result["status"] for stage, result in old_phases.items()
        }
        if isinstance(expected, str):
            assert before["no_clobber"] and after["no_clobber"]
            assert all(point["status"] == 3 and point["bytes"] == 0 and
                       point["diagnostic"] == expected for point in phases.values())
            count_key = "rejected"
            outcome = "CHECK 3 / " + expected
        elif name == unsupported:
            assert before["no_clobber"] and after["no_clobber"]
            assert phases["check"]["status"] == phases["owned"]["status"] == 0
            for stage in ("emit", "named", "absent"):
                point = phases[stage]
                assert (point["status"], point["bytes"], point["diagnostic"]) == (
                    4, 0, "V1-BACKEND-UNSUPPORTED"
                )
            count_key = "c17_boundary"
            outcome = "CHECK 0 / C17 4 / no-clobber"
        else:
            assert all(point["status"] == 0 for point in phases.values())
            assert before["native"] == after["native"] == "PASS"
            assert before["c17_sha256"] == after["c17_sha256"]
            if expected is None:
                count_key = "assertion_stop"
                outcome = "CHECK / owned / C17 → expected assertion stop"
            else:
                count_key = "native_value"
                outcome = "CHECK / owned / C17 → " + str(expected)
        counts[count_key] += 1
        report.append(dict(id=name, sha256=row["sha256"], outcome=outcome))
    return counts, report


def work(path):
    lines = re.findall(r"^(CHECK|C17 replay) operand ([01]) view reads (\d+)$",
                       path.read_text(), re.M)
    assert len(lines) == 4
    result = {name: [int(value) for stage, operand, value in lines if name == stage]
              for name in ("CHECK", "C17 replay")}
    assert all(len(values) == 2 for values in result.values())
    return result


def tests(mode):
    assert (candidate / f"ctest-{mode}.status").read_text().strip() == "0"
    log = (candidate / f"ctest-{mode}.log").read_text()
    total = re.search(r"100% tests passed, 0 tests failed out of (\d+)", log)
    elapsed = re.search(r"Total Test time \(real\) =\s+([\d.]+) sec", log)
    assert total and elapsed
    inventory = records(candidate / f"ctest-{mode}-inventory.json")
    assert len(inventory["tests"]) == int(total[1])
    expected = {"p2277_shared_bool.integration", "p2277_shared_bool_work.unit",
                "p2277_shared_bool_rollback.unit", "p2277_shared_bool_named_output.unit"}
    assert expected <= {item["name"] for item in inventory["tests"]}
    return dict(passed=int(total[1]), seconds=float(elapsed[1]))


head, tree, parent = (candidate / "pin").read_text().split()
assert head == NEW and parent == OLD
assert subprocess.check_output(["git", "show", "-s", "--format=%H %T %P", "HEAD"],
                               text=True).split() == [head, tree, parent]
assert not subprocess.check_output(["git", "status", "--porcelain"])
delta = subprocess.check_output(
    ["git", "diff", "--no-textconv", "--no-ext-diff", "--binary", "--full-index", OLD, NEW]
)
assert delta == contents(candidate / "full-index.diff")
old_cases, original_report = compare(original, published / "fixed-40", candidate / "first-raw")
cases, report = compare(study / "selected", study / "reference-raw",
                        candidate / "selected-raw", unsupported="width-fallback")
trap, trap_report = compare(study / "assert-trap", study / "reference-trap-raw",
                            candidate / "trap-raw")
assert old_cases == {"native_value": 25, "assertion_stop": 1, "rejected": 14}
assert cases == {"native_value": 3, "c17_boundary": 1, "rejected": 2}
assert trap == {"assertion_stop": 1}
old_work = {case: work(study / "first" / f"{case}-work.log")
            for case in ("shared-bool", "independent")}
new_work = {case: work(candidate / f"{case}-work.log")
            for case in ("shared-bool", "independent")}
assert old_work["independent"] == new_work["independent"]
for kind in old_work["shared-bool"]:
    assert all(after < before for before, after in
               zip(old_work["shared-bool"][kind], new_work["shared-bool"][kind], strict=True))
assert sum(new_work["shared-bool"]["CHECK"]) <= 640
assert sum(new_work["shared-bool"]["C17 replay"]) <= 1800
fault_log = (candidate / "fault-receipt.log").read_text()
resource_errors = fault_log.count("integer range replay workspace unavailable")
assert resource_errors > 0
registration = re.search(r"registration OOM rollback (\d+)", fault_log)
checking = re.search(r"actual CHECK OOM rollback (\d+)", fault_log)
allocation = re.search(r"wrapped allocation failures=(\d+) preserved/cleanup; recovery=PASS", fault_log)
assert registration and checking and allocation
assert fault_log.count("old artifact preserved; temporary removed") == 3

receipt = dict(
    head=head, tree=tree, parent=parent, base=BASE,
    diff_bytes=len(delta), diff_sha256=sha256(delta).hexdigest(),
    paths=(candidate / "diff-paths.txt").read_text().splitlines(),
    original_oracle_sha256=digest(original / "oracle.json"),
    selected_oracle_sha256=digest(study / "selected/oracle.json"),
    original_cases=old_cases, focal_cases=cases + trap, work_before=old_work, work_after=new_work,
    local_tests={profile: tests(profile) for profile in ("normal", "address", "undefined")},
    fault_sweeps=dict(registration=int(registration[1]), checking=int(checking[1]),
                       output_allocation=int(allocation[1]), output_io=3,
                       replay_workspace_errors=resource_errors),
)
(candidate / "qualification-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
with (candidate / "qualification-results.md").open("w") as report_file:
    report_file.write(
        "# #2277 共有 Bool 修復の旧新比較\n\n"
        f"旧 HEAD `{OLD}` と修復版 `{NEW}` を比較しました。\n\n"
        "| 測定 | 旧 CHECK 左／右 | 新 CHECK 左／右 | 旧 C17 再検査 左／右 | 新 C17 再検査 左／右 |\n"
        "| --- | --- | --- | --- | --- |\n"
    )
    for case in old_work:
        numbers = (old_work[case]["CHECK"], new_work[case]["CHECK"],
                   old_work[case]["C17 replay"], new_work[case]["C17 replay"])
        report_file.write("| " + case + " | " + " | ".join(
            "／".join(map(str, pair)) for pair in numbers
        ) + " |\n")
    for title, observed in (("局所対照", report + trap_report), ("既存の固定40入力", original_report)):
        report_file.write(f"\n## {title}\n\n| 入力 | SHA-256 | 旧新の実測 |\n| --- | --- | --- |\n")
        for item in observed:
            report_file.write(f"| {item['id']} | `{item['sha256']}` | {item['outcome']} |\n")
print(json.dumps(receipt))
