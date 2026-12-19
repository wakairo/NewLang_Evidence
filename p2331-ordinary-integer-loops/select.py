from pathlib import Path
import re
import shlex
import sys

root = Path(__file__).resolve().parent
build = root / sys.argv[1]
mode = sys.argv[2]
testfile = build / "CTestTestfile.cmake"
# The loop/header unit suite, scalar/current compatibility, published entry
# consumers and range-related published cohorts. OOM sweeps focus on both
# changed mechanisms and the immediately preceding selected contract.
normal_prefixes = (
    "p605_", "p634_", "p1123_", "p1133_", "p1139_", "p1152_", "p2227_",
    "p2234_", "p2260_", "p2271_", "p2277_", "p2282_", "p2287_", "p2290_",
    "p2297_", "p2300_", "p2304_", "p2311_", "p2316_", "p2320_", "p2324_",
    "p2327_", "p2331_",
)
normal_rollback = (
    "p1123_01-stutter-less_oom.unit",
    "p1139_01-add-many_oom.unit",
    "p2234_guarded_division_rollback.unit",
    "p2287_multi_carry_rollback.unit",
    "p2290_integer_conversion_rollback.unit",
    "p2297_loop_candidate_chain_rollback.unit",
    "p2300_loop_range_facts_rollback.unit",
    "p2327_copy_sum_rollback.unit",
)
san_tests = (
    "p1123_native.integration",
    "p1139_01-add-many_current.unit",
    "p2287_integer_iteration_and_conversion.integration",
    "p2297_loop_header_range.integration",
    "p2290_integer_conversions.integration",
    "p2300_loop_range_facts.integration",
    "p2327_copy_sum_transport.integration",
)
build_targets = {
    Path(line).stem
    for line in (build / "CMakeFiles/TargetDirectories.txt").read_text().splitlines()
}
selected = []
targets = set()
for entry in testfile.read_text().splitlines():
    match = re.fullmatch(r"add_test\(\[=\[([^\]]+)\]=\] (.*)\)", entry)
    if not match:
        continue
    name, command = match.groups()
    if mode == "normal":
        include = (name.startswith(("p14_", "p2331_"))
                   or name in normal_rollback
                   or (name.startswith(normal_prefixes)
                       and not ("rollback" in name or "_oom" in name)))
    else:
        include = (name.startswith("p2331_") or name in san_tests)
    if include:
        selected.append(name)
        # Generated test commands contain executable paths and output paths.
        # Build every exact executable target under this build directory.
        for string in shlex.split(command):
            path = Path(string)
            if path.parent == build and path.name in build_targets:
                targets.add(path.name)
out = root / "raw"
(out / f"{mode}-names.txt").write_text("\n".join(sorted(selected)) + "\n")
(out / f"{mode}-targets.txt").write_text("\n".join(sorted(targets)) + "\n")
print(mode, len(selected), "tests", len(targets), "compiled targets")
