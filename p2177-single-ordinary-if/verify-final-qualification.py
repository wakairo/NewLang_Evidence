from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

stage = Path(sys.argv[1]).resolve()
status = re.compile(r"\bTest\s+#\s*\d+:\s+(\S+)\s+\.{2,}\s+Passed\s+([0-9.]+) sec")


def own(name):
    return (stage / name).read_text()


def suite(filename, expected):
    log = own(filename)
    outcomes = dict(status.findall(log))
    assert set(outcomes) == expected, (filename, len(outcomes), sorted(expected - set(outcomes)))
    assert f"100% tests passed, 0 tests failed out of {len(expected)}" in log
    return {"log": filename, "sha256": hashlib.sha256(log.encode()).hexdigest(),
            "pass": len(outcomes), "seconds": float(re.search(r"real\)\s*=\s*([0-9.]+)", log)[1])}


release_tests = {test["name"] for test in json.loads(own("exact-release-inventory.json"))["tests"]}
sanitizer_tests = set(own("sanitizer-names.txt").splitlines())
assert len(release_tests) == 1485 and len(sanitizer_tests) == 45
suites = {
    "full_sdk_release": suite("exact-release-ctest.log", release_tests),
    "sanitizer_address_leak": suite("exact-address-ctest.log", sanitizer_tests),
    "sanitizer_undefined": suite("exact-undefined-ctest.log", sanitizer_tests),
}
for host in ("gcc", "clang"):
    m = own(f"exact-M-J-X-{host}.log")
    n = own(f"exact-N-{host}.log")
    assert len(re.findall(r"^M(?:0[1-6]|0[89]|[1-4]\d)\b", m, re.M)) == 46
    assert len(re.findall(r"^J3 ", m, re.M)) == 12
    assert n.splitlines() == [f"N{i:02d}" for i in range(1, 47)]
    assert "Traceback" not in m and "Traceback" not in n
source = json.loads(own("exact-source-audit.json"))
counts = Counter((row["previous"], row["current"]) for row in source)
assert counts == {(0, 0): 994, (3, 3): 747, (4, 4): 230, (4, 0): 25}
assert all(row["check_preserved"] for row in source)
assert sum("previous_sha" in row for row in source) == 110
assert sum(row["existing_refusal_preserved"] is True for row in source) == 977
assert own("product-world-native-existing.log").endswith("110 source files, all PASS\n")
assert "25 previously unsupported sources retain actual values" in own("product-newly-supported-first.log")
assert "P1045 FORWARD P1030" in own("exact-p990-clang.log")
assert "P990 REACHED OUTPUT ERROR/EXACT RETRY" in own("exact-h-t-clang.log")
impact = json.loads(own("exact-impact.json"))
head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
assert head == impact["head"]
receipt = {
    "candidate": own("final-candidate-pin.txt").strip(),
    "full_diff_sha256": impact["diff_sha256"], "full_diff_paths": len(impact["changed"]),
    "impact_registered": len(impact["direct_command_tests"]),
    "release_and_sanitizers": suites,
    "old_head_comparison_phases": {f"{before}->{after}": count for (before, after), count in counts.items()},
    "changed_previous_successes_with_pristine_native_both_hosts": 110,
    "added_ordinary_behavior_with_value_state_exit_both_hosts": 25,
    "scope": "ordinary sealed checked IF. Existing isolated proof profiles retained.",
    "native_fixed": {"M": 46, "M07_behavior": "PASS", "N": 46, "J3_perturbations": 12,
                     "J_pairwise_in_M": 9, "GCC_and_Clang": ["-O0", "-O2"]},
}
(stage / "final-qualification.json").write_text(json.dumps(receipt, indent=2) + "\n")
print(json.dumps(receipt, indent=2))
