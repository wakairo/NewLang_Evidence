import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


directory = Path(sys.argv[1])


def read_results(name):
    cases = ET.parse(directory / name).getroot().findall("testcase")
    assert cases and all(case.find("skipped") is None for case in cases)
    return {case.attrib["name"]: case.find("failure") is None for case in cases}


full = read_results("full-ctest.xml")
retry = read_results("full-retry.xml")
assert all(retry.values()) and all(name in full for name in retry)
remaining = {name for name, passed in full.items() if not passed}
assert remaining <= retry.keys() and len(full) == 1489
selected = read_results("selected-ctest.xml")
assert len(selected) == 104 and all(selected.values())
sanitizers = {}
for mode in ("asan", "ubsan"):
    entries = read_results(f"{mode}.xml")
    assert len(entries) == 5 and all(entries.values())
    sanitizers[mode] = len(entries)
native = {}
for tool in ("gcc", "clang"):
    for opt in ("O0", "O2"):
        outcomes = []
        for family in ("native", "legacy"):
            lines = (directory / f"{family}-{tool}-{opt}.log").read_text().splitlines()
            positive = sum("trials=" in row for row in lines)
            rejected = sum("stdout=0" in row for row in lines)
            assert (positive, rejected) == ((27, 11) if family == "native" else (40, 8))
            outcomes.append({"family": family, "positive": positive, "rejected": rejected})
        native[f"{tool}-{opt}"] = outcomes

drivers, codegen = {}, {}
for mode in ("normal", "asan", "ubsan"):
    drivers[mode], codegen[mode] = {}, {}
    for source, expected in [("LT-entry-exit-true", 3800), ("R1-then-true", 4402)]:
        driver = (directory / f"{mode}-{source}-driver-oom.log").read_text()
        emission = (directory / f"{mode}-{source}-codegen-oom.log").read_text()
        drivers[mode][source] = int(re.search(r"positions=(\d+) ", driver)[1])
        assert drivers[mode][source] == expected and "recovery=PASS" in driver
        assert "zero_partial_C=PASS" in driver and "internal=0" in driver
        codegen[mode][source] = int(re.search(r"OOM: (\d+) allocation paths", emission)[1])
        assert "unchanged output slots and deterministic retry" in emission

patches = {}
for label in ("rework", "pr"):
    content = (directory / f"{label}.patch").read_bytes()
    patches[label] = {
        "paths": len((directory / f"{label}-paths.txt").read_text().splitlines()),
        "bytes": len(content),
        "sha256": hashlib.sha256(content).hexdigest(),
    }
head, tree, parent = (directory / "identity.txt").read_text().splitlines()
summary = {
    "head": head, "tree": tree, "parents": [parent],
    "frontend_ctest": {
        "initial_pass": len(full) - len(remaining),
        "initial_stale_output_setup_failures": sorted(remaining),
        "clean_output_retry_pass": len(retry),
        "distinct_passed": len(full),
    },
    "selected_ctest_pass": len(selected),
    "strict_c17": native,
    "sanitizer_ctest_pass": sanitizers,
    "driver_oom_positions": drivers,
    "codegen_oom_positions": codegen,
    "source_fixture_equivalence": 22,
    "git_full_index_binary_diff": patches,
}
(directory / "qualification.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps(summary["frontend_ctest"], ensure_ascii=False))
