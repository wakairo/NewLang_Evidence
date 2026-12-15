from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys

evidence = Path(sys.argv[1]).resolve()
first, final = evidence / "first", evidence / "final"
frozen = json.loads((first / "oracle.json").read_text())
baseline = json.loads((first / "raw/summary.json").read_text())
observations = json.loads((final / "fixed-40/summary.json").read_text())
rows = []
counts = Counter()
for case, old, new in zip(frozen, baseline, observations, strict=True):
    name = case["id"]
    assert name == old["id"] == new["id"]
    assert case["sha256"] == old["source_sha256"] == new["source_sha256"]
    expected = case["expected"]
    assert expected == old["oracle"] == new["oracle"]
    files = (first / "frozen" / (name + ".pank"),
             first / "raw" / name / "source.pank",
             final / "fixed-40" / name / "source.pank")
    assert all(sha256(file.read_bytes()).hexdigest() == case["sha256"] for file in files)
    assert old["no_clobber"] and all(
        phase["status"] == 3 and phase["bytes"] == 0 for phase in old["stages"].values()
    )
    if isinstance(expected, str):
        assert new["no_clobber"] and set(new["stages"]) == {"check", "emit", "named", "absent"}
        assert all(phase["status"] == 3 and phase["diagnostic"] == expected and phase["bytes"] == 0
                   for phase in new["stages"].values())
        counts["refused"] += 1
        outcome = "CHECK 3 / " + expected
    else:
        assert all(phase["status"] == 0 for phase in new["stages"].values())
        assert "owned" in new["stages"] and new["native"] == "PASS"
        if expected is None:
            counts["trap"] += 1
            outcome = "CHECK / owned / C17 → assertion trap"
        else:
            counts["native_values"] += 1
            outcome = "CHECK / owned / C17 → " + str(expected)
    rows.append((name, case["sha256"], old["stages"]["check"]["diagnostic"], outcome))
assert counts == {"refused": 14, "trap": 1, "native_values": 25}

test_counts, elapsed = {}, {}
for profile in ("normal", "address", "undefined"):
    status = final / f"ctest-{profile}.status"
    assert status.read_text().strip() == "0", profile
    log = (final / f"ctest-{profile}.log").read_text()
    total = re.search(r"100% tests passed, 0 tests failed out of (\d+)", log)
    assert total, profile
    timing = re.search(r"Total Test time \(real\) =\s+([\d.]+) sec", log)
    assert timing, profile
    inventory = json.loads((final / f"ctest-{profile}-inventory.json").read_text())
    test_counts[profile] = int(total[1])
    assert len(inventory["tests"]) == test_counts[profile]
    elapsed[profile] = float(timing[1])

assert sum(line.endswith(" PASS") for line in (final / "clang-bounds_followup.log")
           .read_text().splitlines()) == 34
assert sum(line.endswith(" PASS") for line in (final / "clang-perturbations.log")
           .read_text().splitlines()) == 75
replay = (final / "p1699-replay.log").read_text()
for name in ("decoy", "let-arm"):
    assert name + " CHECK=0 C17=0 named verified" in replay
assert "zero-bound CHECK=3 C17=3 named verified" in replay
assert "PASS 89592" in (final / "interval-oracle.log").read_text()
assert "PASS 31806 input pairs in each of four host/optimization runs" in (
    final / "native-interval-grid.log").read_text()
assert "Pinned CI format check passed" in (final / "format-ci.log").read_text()
fault_log = (final / "p2277-fault-receipt.log").read_text()
registration = re.search(r"registration OOM rollback (\d+)", fault_log)
checking = re.search(r"actual CHECK OOM rollback (\d+)", fault_log)
output = re.search(r"wrapped allocation failures=(\d+) preserved/cleanup; recovery=PASS", fault_log)
assert registration and checking and output
assert fault_log.count("old artifact preserved; temporary removed") == 3

head, tree, parent = (final / "pin").read_text().split()
base = "71c636b15a073033ae8ac16374ff01504a354331"
assert subprocess.check_output(["git", "show", "-s", "--format=%H %T %P", "HEAD"],
                               text=True).split() == [head, tree, parent]
chain = subprocess.check_output(["git", "rev-list", "--reverse", "--parents",
                                 f"{base}..{head}"], text=True).splitlines()
previous = base
for commit, sole_parent in (line.split() for line in chain):
    assert previous == sole_parent
    previous = commit
assert previous == head and [line.split()[0] for line in chain] == (
    final / "commits").read_text().splitlines()
assert not subprocess.check_output(["git", "status", "--porcelain"])
diff = (final / "full-index.diff").read_bytes()
assert diff == subprocess.check_output(
    ["git", "diff", "--no-ext-diff", "--no-textconv", "--binary", "--full-index", base, head]
)
receipt = dict(
    head=head, tree=tree, parent=parent, base=base, commits=chain,
    cases=counts, fixed_oracle_sha256=sha256((first / "oracle.json").read_bytes()).hexdigest(),
    ctest_passed=test_counts, elapsed_seconds=elapsed,
    strict_clang_regressions={"bounds": 34, "perturbations": 75},
    arithmetic_oracle_checks=89592, native_input_pairs_per_host_mode=31806,
    fault_sweeps={"registration": int(registration[1]), "checking": int(checking[1]),
                  "output_allocations": int(output[1]), "output_io": 3},
    diff_bytes=len(diff), diff_sha256=sha256(diff).hexdigest(),
    paths=(final / "diff-paths.txt").read_text().splitlines(),
)
(final / "qualification-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
with (final / "qualification-results.md").open("w") as report:
    report.write(
        "# P #2277 固定入力の到達と実値\n\n"
        f"採用済み main `{base}` と修復版 `{head}` を比較。\n"
        "実値は真正 owned の束縛から観測位置を求め、GCC と Clang の O0／O2 で照合した。"
        "負例では標準出力ゼロ・既存出力の内容と inode／mtime／ctime・新規ファイル未生成を確認した。\n\n"
        "| 入力 | SHA-256 | main の最初の CHECK 診断 | 修復版の到達と結果 |\n"
        "| --- | --- | --- | --- |\n"
    )
    for name, checksum, prior, result in rows:
        report.write(f"| {name} | `{checksum}` | {prior} | {result} |\n")
print(json.dumps(receipt))
