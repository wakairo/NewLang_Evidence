#!/usr/bin/env bash
set -euo pipefail
base=56cd3ec0746efc9ddf7878733b88fd308519cb6b
head=$(sed -n '1p' receipts/production-final.git)
tree=$(sed -n '2p' receipts/production-final.git)
suffix=${head:0:8}
full="raw/full-$suffix"
test "$(git -C source rev-parse HEAD)" = "$head"
test "$(git -C source rev-parse HEAD^{tree})" = "$tree"
test "$(git -C source show -s --format=%P HEAD)" = "$base"
test -z "$(git -C source status --porcelain=v1)"
git -C source diff --full-index --binary --no-ext-diff "$base" "$head" \
    | cmp - receipts/production-final.diff
test "$(cat raw/production-final-format-replay.status)" = 0
test "$(cat raw/production-llvm-final/ctest.status)" = 0
test "$(cat raw/production-llvm-final/pin.stdout)" = "$(head -n 3 receipts/production-final.git)"
python3 -B - "$full" "$head" "$tree" "$base" <<'PY'
import hashlib
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

full = Path(sys.argv[1])
head, tree, base = sys.argv[2:]
impact = json.loads((full / "impact.json").read_text())
assert (impact["head"], impact["tree"], impact["base"]) == (head, tree, base)
inventory = json.loads((full / "inventory.stdout").read_text())["tests"]
names = set(row["name"] for row in inventory)
assert names == set(impact["selected"])
assert (full / "pin.stdout").read_text().splitlines()[:3] == [head, tree, base]
assert (full / "build.status").read_text().strip() == "0"
execution = json.loads((full / "execution.json").read_text())
assert execution["executed"] == execution["registered"] == len(names)
assert not any(execution[key] for key in ("missing", "skipped"))
registry = json.loads(Path("raw/production-base-inventory/registration-delta.json").read_text())
assert registry == {
    "prior": 1463,
    "existing_retained": 1463,
    "added": sorted((
        "p2155_product_result_and_change.integration",
        "p2155_product_result_rollback.unit",
        "p2155_applied_product_rollback.unit",
    )),
    "removed": [],
}
for history in ("p634_historical_hash.unit", "p605_arithmetic_comparison.integration",
                "p1117_native.integration", "p1208_native.integration"):
    assert history in names
    assert impact["selected"][history]["build_targets"]
for prefix in ("p1098_", "p1492_", "p2127_"):
    assert any(name.startswith(prefix) for name in names)
assert not set(impact["changed"]).intersection(impact["frozen_proof_paths"])
cases = {e.attrib["name"]: e for e in ET.parse(full / "junit.xml").iter("testcase")}
assert names == set(cases)
timeout_name = "p1738_guarded_scoped_helper_native.integration"
if execution["failures"]:
    assert execution["failures"] == [timeout_name]
    assert (full / "ctest.status").read_text().strip() == "8"
    timeout = cases[timeout_name].find("failure")
    assert timeout is not None and timeout.get("message") == "Timeout", ET.tostring(cases[timeout_name])
    replay = Path("raw/production-p1738-timeout-replay")
    assert (replay / "pin.stdout").read_text().splitlines()[:3] == [head, tree, base]
    assert (replay / "ctest.status").read_text().strip() == "0"
    assert (replay / "compiler.stdout").read_text().split()[0] == (
        full / "compiler.stdout").read_text().split()[0]
    reruns = list(ET.parse(replay / "junit.xml").iter("testcase"))
    assert len(reruns) == 1 and reruns[0].get("name") == timeout_name
    assert reruns[0].get("status") == "run" and reruns[0].find("failure") is None
    print(f"normal initial timeout {timeout_name} {cases[timeout_name].get('time')} sec")
    print(f"normal isolated exact compiler repeat {timeout_name} {reruns[0].get('time')} sec")
else:
    assert (full / "ctest.status").read_text().strip() == "0"
prior = json.loads(Path("raw/full-3b4f372c/execution.json").read_text())
assert prior["failures"] == ["p1092_source_boundaries.integration"]
first = {e.get("name"): e for e in ET.parse("raw/full-3b4f372c/junit.xml").iter("testcase")}
print(f"prior same scanner and compiler {timeout_name} {first[timeout_name].get('time')} sec")
for mode in ("asan", "ubsan"):
    core = Path(f"raw/{mode}-{head[:8]}")
    assert (core / "pin.stdout").read_text().splitlines()[:3] == [head, tree, base]
    assert (core / "build.status").read_text().strip() == "0"
    assert (core / "ctest.status").read_text().strip() == "0"
    run = json.loads((core / "execution.json").read_text())
    assert run["executed"] == run["registered"]
    assert not any(run[key] for key in ("missing", "skipped", "failures"))
    print(f"{mode} {run['executed']}/{run['registered']}")
for path in (full / "impact.json", full / "selected.txt", full / "junit.xml",
             full / "execution.json", Path("receipts/production-final.diff")):
    print(f"SHA-256 {hashlib.sha256(path.read_bytes()).hexdigest()}  {path}")
print(f"normal {execution['executed']}/{execution['registered']}")
for label in ("p2155_applied_product_rollback.unit", "p2155_product_result_rollback.unit"):
    raw = cases[label].findtext("system-out", default="")
    print(label, " / ".join(line for line in raw.splitlines() if "OOM rollback" in line))
for row in ("build.started", "build.finished", "ctest.started", "ctest.finished"):
    print(row, (full / row).read_text().strip())
PY
