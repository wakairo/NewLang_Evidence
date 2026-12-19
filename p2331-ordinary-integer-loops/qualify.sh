#!/usr/bin/env bash
set -euo pipefail
export PATH=/workspace/newlang-tools/bin:$PATH TMPDIR=/workspace/scratch/p2331/tmp
export ASAN_OPTIONS=detect_leaks=1 UBSAN_OPTIONS=halt_on_error=1
mode=$1
build=$2
jobs=$3
cd "$(dirname "$0")/source"
test "$(git rev-parse HEAD)" = 5915e51a57512a31d4cbb3f2697e4938e10445ce
cmake -S . -B "../$build" >"../raw/$mode-final-configure.log" 2>&1
python3 -B ../select.py "$build" "$mode"
mapfile -t targets <"../raw/$mode-targets.txt"
cmake --build "../$build" --parallel "$jobs" --target "${targets[@]}" >"../raw/$mode-final-build.log" 2>&1
ctest --test-dir "../$build" --tests-from-file "../raw/$mode-names.txt" \
    --show-only=json-v1 >"../raw/$mode-final-inventory.json"
ctest --test-dir "../$build" --tests-from-file "../raw/$mode-names.txt" \
    --parallel "$jobs" --output-on-failure >"../raw/$mode-ctest.log" 2>&1
