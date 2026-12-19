#!/usr/bin/env bash
set -euo pipefail
export PATH=/workspace/newlang-tools/bin:$PATH
export TMPDIR=/workspace/scratch/p2331/repair-7858724859/tmp
export ASAN_OPTIONS=detect_leaks=1 UBSAN_OPTIONS=halt_on_error=1
build=$1
jobs=$2
cd "$(dirname "$0")/source"
test "$(git rev-parse HEAD)" = 6aeb78c50726643851899bfe20043694ef757060
test -z "$(git status --porcelain)"
cmake -S . -B "../$build" >"../raw/$build-final-configure.log" 2>&1
python3 -B ../qualify.py "$build"
mapfile -t targets <"../raw/$build-targets.txt"
cmake --build "../$build" --parallel "$jobs" --target "${targets[@]}" >"../raw/$build-final-build.log" 2>&1
ctest --test-dir "../$build" --tests-from-file "../raw/$build-names.txt" --show-only=json-v1 >"../raw/$build-inventory.json"
ctest --test-dir "../$build" --tests-from-file "../raw/$build-names.txt" --parallel "$jobs" --output-on-failure >"../raw/$build-ctest.log" 2>&1
tail -6 "../raw/$build-ctest.log"
cp "../$build/Testing/Temporary/LastTest.log" "../raw/$build-LastTest.log"
