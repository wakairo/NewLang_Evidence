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

test -d "$cfg/tmp"

select=""
export TMPDIR="$cfg/tmp" LC_ALL=C PATH="/workspace/newlang-tools/bin:/workspace/p1544-6afecbd5/repo/.deps/toolchains/debian-13-x86_64-7c9921be7919a10d/newlang-llvm-23.1.3-linux-x64/bin:$PATH"
export ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1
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
