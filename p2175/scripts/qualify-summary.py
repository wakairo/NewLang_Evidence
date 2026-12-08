"""Reconcile exact-candidate build, phase, execution and Git receipts."""

from datetime import datetime
import hashlib
import json
from pathlib import Path
import subprocess

root = Path.cwd()
qualification = root / "raw" / "qualification-repaired"
stopped = root / "raw" / "qualification-public"
first_full = root / "raw" / "qualification"
receipts = root / "receipts"


def read(path):
    return json.loads(path.read_text())


def check(relative):
    prefix = qualification / relative
    assert Path(str(prefix) + ".status").read_text().strip() == "0", prefix


def elapsed(relative):
    prefix = qualification / relative
    start, end = (
        datetime.fromisoformat(Path(str(prefix) + "." + edge).read_text().strip())
        for edge in ("started", "finished")
    )
    return (end - start).total_seconds()


for item in ("format", "before/build", "after/build", "frozen-gate", "impact",
             "native-matrix", "field-scope", "node-emission-control/run",
             "ctest", "runtime", "address/ctest", "undefined/ctest"):
    check(item)

git = ["git", "-C", str(root / "source")]
head, tree, parent = (qualification / "head.git").read_text().split()
assert [head, tree, parent] == subprocess.check_output(
    [*git, "show", "-s", "--format=%H %T %P"], text=True
).split()
assert not subprocess.check_output([*git, "status", "--porcelain"])
assert parent == (stopped / "head.git").read_text().split()[0]
subprocess.run(["sha256sum", "-c", "receipts/stop-safety.sha256"],
               cwd=root, check=True, capture_output=True)
first_sanitizer = read(stopped / "address" / "execution.json")
assert set(first_sanitizer["failed"]) == {
    "p2167_copy_product_join.integration",
    "p2175_ordinary_if_edges.integration",
    "p2175_ordinary_if_edges_owned.unit",
}
diff = (qualification / "full-index.diff").read_bytes()
assert diff == subprocess.check_output(
    [*git, "diff", "--binary", "--full-index", "6d0e2d7fbe4780fad1889c5fc38d2f9204467dea", head]
)
impact = read(qualification / "impact.json")
assert impact["head"] == head

results = {}
for label, folder in (("GCC Release", ""), ("Clang ASan/LSan", "address"),
                      ("Clang UBSan", "undefined")):
    obs = read(qualification / folder / "execution.json")
    assert obs["selected"] == obs["observed"]
    assert not any(obs[key] for key in ("missing", "unexpected", "duplicates",
                                        "skipped", "failed"))
    results[label] = {"pass": obs["observed"],
                      "seconds": elapsed(str(Path(folder) / "ctest"))}

matrix = read(qualification / "native" / "matrix.json")
assert len(matrix) == 40 and all(row["build"] == row["run"] == 0 for row in matrix)
assert len((qualification / "old-c17-byte-equality.txt").read_text().splitlines()) == 8
old = (root / "raw" / "r-exposed" / "base" / "frozen.status").read_text().strip()
phase = (qualification / "frozen-gate.stdout").read_text()
assert old == "1" and "FAIL" not in phase and "INTERFACE GAP" not in phase
assert sum(line.startswith("PASS public SOURCE/CHECK") for line in phase.splitlines()) == 11
assert sum(line.startswith("authenticated normal arm=") for line in phase.splitlines()) == 2
original = root / "raw" / "work" / "formatter" / "original.tokens"
formatted = root / "raw" / "work" / "formatter" / "current.tokens"
assert original.read_bytes() == formatted.read_bytes()
initial_execution = read(first_full / "execution.json")
assert initial_execution["selected"] == initial_execution["observed"]
assert set(initial_execution["failed"]) == {
    "p713_if_field_native.integration", "p1152_native.integration",
    "p1079_field_if_0.integration",
}

record = {
    "base": impact["base"], "head": head, "tree": tree, "parent": parent,
    "path_count": len(impact["paths"]), "diff_bytes": len(diff),
    "diff_sha256": hashlib.sha256(diff).hexdigest(),
    "targets_from_diff": len(impact["transitive_targets"]),
    "ctests_with_affected_executable": len(impact["direct_executable_ctests"]),
    "native_compile_run_pairs": len(matrix), "existing_c17_byte_equal": 8,
    "first_full_head": (first_full / "head.git").read_text().split()[0],
    "first_full_red": initial_execution["failed"],
    "stopped_head": parent,
    "stopped_asan_red": first_sanitizer["failed"],
    "results": results,
}
(receipts / "local-qualification.json").write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps(record, indent=2))
