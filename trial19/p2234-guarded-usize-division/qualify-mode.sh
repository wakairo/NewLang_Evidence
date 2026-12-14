#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
root="$PWD"
mode=$1
cfg="$root/qualify-$mode"
dest="$root/qualified"
head="$(cut -d' ' -f1 "$dest/identity.txt")"
test "$head" = "$(git -C source rev-parse HEAD)"
test -z "$(git -C source status --porcelain)"
mkdir "$cfg" "$cfg/tmp"
export TMPDIR="$cfg/tmp" LC_ALL=C PATH="/workspace/newlang-tools/bin:/workspace/p1544-6afecbd5/repo/.deps/toolchains/debian-13-x86_64-7c9921be7919a10d/newlang-llvm-23.1.3-linux-x64/bin:$PATH"
export ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1
{
    date -u +%FT%TZ
    df -h "$cfg"
    df -i "$cfg"
    command -v gcc clang cmake ctest python3
    gcc --version |head -n 1
    clang --version |head -n 1
    cmake --version |head -n 1
    printf '%s\n' "$TMPDIR"
} >"$dest/$mode-preflight.txt"
select='^(p2234_|p2227_|p1544_|p1549_|p1561_|p1567_|p1572_|p1592_|p1645_|p1650_|p1677_|p1694_|p2103_|p2143_if_field|p2177_frozen_if|p2186_entry_evidence|p1117_native|p694_named_output)'
opts=(-DNEWLANG_FRONTEND_ONLY=ON)
case "$mode" in
    release)
        opts+=(-DCMAKE_BUILD_TYPE=Release -DNEWLANG_SANITIZER=none)
        select=''
        ;;
    address|undefined)
        opts+=(-DCMAKE_BUILD_TYPE=Debug "-DNEWLANG_SANITIZER=$mode"
               "-DCMAKE_C_COMPILER=$(command -v clang)")
        ;;
    *) exit 2 ;;
esac
cmake -S source -B "$cfg" "${opts[@]}" >"$dest/$mode-configure.log" 2>&1
if [ "$mode" = release ]; then
    cmake --build "$cfg" --parallel 3 >"$dest/$mode-build.log" 2>&1
else
    python3 - "$cfg" "$select" <<'PY' >"$dest/$mode-targets.txt"
from pathlib import Path
import re
import shlex
import sys

root = Path(sys.argv[1])
pattern = re.compile(sys.argv[2])
targets = {Path(line).name.removesuffix(".dir") for line in
           (root / "CMakeFiles/TargetDirectories.txt").read_text().splitlines()}
needed = {"newlangc", "p2227_observe", "p2234_owned", "p694_fault_test",
          "p2119_owned", "p718_gate_test", "p733_driver_test"}
for f in root.rglob("CTestTestfile.cmake"):
    for name, command in re.findall(r"^add_test\(\[=\[(.*?)\]=\] (.*)\)$", f.read_text(), re.M):
        if not pattern.search(name):
            continue
        for arg in shlex.split(command):
            path = Path(arg)
            if path.parent == root and path.name in targets:
                needed.add(path.name)
print(*sorted(needed), sep="\n")
PY
    mapfile -t targets <"$dest/$mode-targets.txt"
    cmake --build "$cfg" --parallel 2 --target "${targets[@]}" >"$dest/$mode-build.log" 2>&1
fi
printf '%s\n' "$head" >"$dest/$mode-head.txt"
sha256sum "$cfg"/{newlangc,p2227_observe,p2234_owned,p733_driver_test,p694_fault_test,p2119_owned} >"$dest/$mode-binaries.sha256"
args=()
jobs=4
if [ -n "$select" ]; then
    args=(-R "$select")
    jobs=1
fi
ctest --test-dir "$cfg" "${args[@]}" --show-only=json-v1 >"$dest/$mode-inventory.json"
if [ "$mode" = release ]; then
    mkdir "$dest/native-clang"
    python3 source/tests/p2234/run.py "$cfg/newlangc" "$cfg/p2227_observe"         "$cfg/p2234_owned" clang none "$dest/native-clang" >"$dest/native-clang.log"
fi
suite=0
ctest --test-dir "$cfg" "${args[@]}" --parallel "$jobs" --output-on-failure     --output-junit "$dest/$mode.xml" >"$dest/$mode.log" 2>&1 || suite=$?
printf '%s\n' "$suite" >"$dest/$mode-ctest.status"
tail -n 12 "$dest/$mode.log"
source="$root/source/tests/p2234/serial_rate_guard.pank"
"$cfg/p733_driver_test" oom "$source" >"$dest/$mode-driver-oom.log" 2>&1
test "$head" = "$(git -C source rev-parse HEAD)"
