"""Check captured qualification receipts before the compiler push."""

from datetime import datetime
import json
from pathlib import Path
import re
import subprocess


root = Path.cwd()
chosen = root / "raw/qualification-v2"
initial = root / "raw/qualification"
receipts = root / "receipts"


def read(path):
    return json.loads(path.read_text())


def zero(prefix):
    assert Path(str(prefix) + ".status").read_text().strip() == "0", prefix


def elapsed(prefix):
    start, end = (datetime.fromisoformat(Path(str(prefix) + "." + label).read_text().strip())
                  for label in ("started", "finished"))
    return (end - start).total_seconds()


base_red = read(initial / "execution.json")
assert base_red["selected"] == base_red["observed"] == 1473
assert set(base_red["failed"]) == {
    "p603_comparison_native.integration", "p504_equality_native.integration",
    "p2143_if_comparison.integration", "p2067_ordinary_bool_result.integration",
}
assert base_red["skipped"] == []

for entry in ("after/build", "after/inventory", "impact", "ctest", "runtime", "symbols",
              "runtime-companions", "runtime-edges", "address-complete/build", "address-complete/ctest",
              "undefined-complete/build", "undefined-complete/ctest"):
    zero(chosen / entry)
for entry in ("raw/native-v2/matrix", "raw/state-audit-v2/measure", "raw/format-v2/check"):
    zero(root / entry)

results = {}
for label, subdir, count in (
    ("GCC Release frontend", "", 1473),
    ("Clang ASan/LSan selected", "address-complete", 26),
    ("Clang UBSan selected", "undefined-complete", 26),
):
    folder = chosen / subdir
    row = read(folder / "execution.json")
    assert row["selected"] == row["observed"] == count
    assert not any(row[field] for field in ("missing", "unexpected", "duplicates", "skipped", "failed"))
    results[label] = {"pass": count, "ctest_elapsed_s": elapsed(folder / "ctest")}
for mode in ("address", "undefined"):
    initial_sanitizer = read(chosen / mode / "execution.json")
    assert initial_sanitizer["failed"] == ["p2143_if_field.integration"]
    assert "FileNotFoundError" in (chosen / mode / "ctest.stdout").read_text()

impact = read(chosen / "impact.json")
head, tree, parent = (receipts / "candidate.git").read_text().split()
status = subprocess.check_output(["git", "-C", "source-v2", "status", "--porcelain"])
pin = subprocess.check_output(["git", "-C", "source-v2", "show", "-s", "--format=%H %T %P"],
                              text=True).strip().split()
assert not status and pin == [head, tree, parent]
assert impact["base"] == parent and impact["head"] == head and len(impact["paths"]) == 16
native = read(root / "raw/native-v2/specimens/matrix.json")
assert len(native) == 40 and all(x["build"] == x["run"] == 0 for x in native)
runtime = (chosen / "runtime.stdout").read_text()
faults = dict((kind, int(count)) for kind, count in
              re.findall(r"(registration|actual CHECK) OOM rollback (\d+)", runtime))
assert set(faults) == {"registration", "actual CHECK"} and min(faults.values()) > 0
audit = (root / "raw/state-audit-v2/measure.stdout").read_text().strip()
report = {
    "base": parent, "head": head, "tree": tree,
    "delta_sha256": (receipts / "candidate.diff.sha256").read_text().split()[0],
    "initial_candidate": (receipts / "first-private/candidate.git").read_text().split()[0],
    "initial_failed": base_red["failed"],
    "initial_ctest_elapsed_s": elapsed(initial / "ctest"),
    "qualified": results, "strict_c17_native_pairs": len(native),
    "rollback_allocation_sites": faults, "place_audit": audit,
    "affected_targets": len(impact["transitive_targets"]),
    "direct_executable_ctests": len(impact["direct_executable_ctests"]),
    "initial_sanitizer_setup_failure": "P2143 needs the runtime p718_gate_test executable",
}
(receipts / "qualification-summary.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
