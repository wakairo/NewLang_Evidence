"""Check test registration versus execution and write the exact P receipt."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys


phase = Path(sys.argv[1]).resolve()
read = lambda path: path.read_text()
impact_path = phase / "qualification-impact.json"
impact = json.loads(impact_path.read_bytes())
registered = json.loads((phase / "release-qualified-inventory.json").read_bytes())["tests"]
all_names = {case["name"] for case in registered}
status = re.compile(r"\bTest\s+#\d+:\s+(\S+)\s+\.{2,}\s+Passed\s+([0-9.]+) sec")
compare = {
    "release": ("release-qualified-ctest.log", 1485),
    "asan": ("asan-qualified-ctest.log", 28),
    "ubsan": ("ubsan-qualified-ctest.log", 28),
    "affected_first": ("release-qualified-legacy.log", 11),
}
suites = {}
for suite, (filename, count) in compare.items():
    data = (phase / filename).read_bytes()
    text = data.decode()
    lines = status.findall(text)
    assert len(lines) == len(dict(lines)) == count, (suite, len(lines))
    assert f"100% tests passed, 0 tests failed out of {count}" in text
    if suite == "release":
        assert set(dict(lines)) == all_names
    suites[suite] = {
        "log": filename, "sha256": hashlib.sha256(data).hexdigest(),
        "total": count, "names_and_seconds": dict(lines),
        "wall_seconds": float(re.search(r"real\)\s*=\s*([0-9.]+)", text)[1]),
    }

scanned = phase / "old-coverage/baseline-native-audit/rows.jsonl"
phase_counts = Counter((r["base"], r["candidate"])
                       for r in map(json.loads, read(scanned).splitlines()))
assert phase_counts == {(0, 0): 939, (3, 3): 747, (4, 4): 255, (4, 0): 54, (3, 0): 1}
assert not json.loads((scanned.parent / "changed-previous-successes.json").read_bytes())
head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
assert impact["head"] == head
release = suites["release"]["names_and_seconds"]
summary = {
    "head": head, "base": impact["base"], "diff_sha256": impact["diff_sha256"],
    "diff_paths": len(impact["changed"]),
    "direct_and_transitive_targets": len(impact["transitive_targets"]),
    "direct_and_dependency_ctest_matches": len(impact["direct_command_tests"]),
    "registry_without_direct_matches": sorted(all_names - set(impact["direct_command_tests"])),
    "main_fixture_status_pairs": {f"{a}->{b}": n for (a, b), n in sorted(phase_counts.items())},
    "main_fixture_old_success_bytes_unchanged": 939,
    "frozen_m_native": 46, "m07_equal": True, "frozen_n_native_p_runs": 46,
    "j3_variants": 12, "j_pairwise_in_m": 9,
    "local_release_compiler_sha256": hashlib.sha256(
        (phase / "release-qualified/newlangc").read_bytes()).hexdigest(),
    "suites": {key: {k: v for k, v in suite.items() if k != "names_and_seconds"}
               for key, suite in suites.items()},
    "selected_tests_as_release": {
        key: release[key] for key in ("p2175_ordinary_if_edges.integration",
                                      "p2177_frozen_if_native.integration",
                                      "p2177_stdout_oom.unit")
    },
}
(phase / "final-impact-execution.json").write_text(json.dumps(suites, indent=2) + "\n")
(phase / "final-receipt.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps(summary, indent=2))
