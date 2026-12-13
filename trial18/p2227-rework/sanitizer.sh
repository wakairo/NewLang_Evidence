#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mode=$1
case "$mode" in address|undefined) ;; *) exit 2 ;; esac
head="$(git -C source rev-parse HEAD)"
select='^(p718_if_return_proof_oom|p2143_if_field|p2095_scoped_return_predicate|p2103_scoped_return_prewrite_copy|p2106_dual_difference_guard|p694_named_output|p2208_writer_.*|p2212_writer_.*|p2218_terminal_block_.*|p2227_.*|p1304_.*|p2146_scoped_ref_copy|p2175_ordinary_if_edges|p2177_frozen_if_native|p2186_entry_evidence|p706_ref_write_native|p701_stateful_native|r675_(blind_source_owned_native|index1_native_or_backend4)|p671_(packet_stamp|route_stamp|pair_control)|p685_zero_formal_u8|p679_device_settings_swap|p990_(new_native|p986_native)|p1146_native|p1098_native|p1117_native|fixed_field_checked_c|p137[25]_legacy_C_origin)\.'
python3 - "$mode" "$select" <<'PY' >"rework/qualified/$mode-targets.txt"
from pathlib import Path
import re
import shlex
import sys

directory = Path(sys.argv[1]).resolve()
selected = re.compile(sys.argv[2])
available = {
    Path(directory).name.removesuffix(".dir")
    for directory in (directory / "CMakeFiles/TargetDirectories.txt").read_text().splitlines()
}
target = {"p990_oom", "p2119_owned", "p733_driver_test", "p694_fault_test", "p2186_entry_gate"}
for cmake in directory.rglob("CTestTestfile.cmake"):
    for test, args in re.findall(r"^add_test\(\[=\[(.*?)\]=\] (.*)\)$", cmake.read_text(), re.M):
        if not selected.search(test):
            continue
        for arg in shlex.split(args):
            path = Path(arg)
            if path.parent == directory and path.name in available:
                target.add(path.name)
print(*sorted(target), sep="\n")
PY
mapfile -t targets <"rework/qualified/$mode-targets.txt"
cmake --build "$mode" --parallel 2 --target "${targets[@]}" >"rework/qualified/$mode-build.log" 2>&1
ctest --test-dir "$mode" --show-only=json-v1 -R "$select" >"rework/qualified/$mode-inventory.json"
printf '%s\n' "$head" >"rework/qualified/$mode-head.txt"
suite=0
ctest --test-dir "$mode" --parallel 2 -R "$select" --output-on-failure \
    --output-junit "$PWD/rework/qualified/$mode.xml" >"rework/qualified/$mode.log" 2>&1 || suite=$?
printf '%s\n' "$suite" >"rework/qualified/$mode-ctest.status"
bash rework/qualify-faults.sh "$mode" >"rework/qualified/$mode-faults.log" 2>&1
test "$(git -C source rev-parse HEAD)" = "$head"
tail -4 "rework/qualified/$mode.log"
