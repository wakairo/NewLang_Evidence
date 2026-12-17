#!/usr/bin/env bash
set -euo pipefail
out=/workspace/scratch/p2304
pin=$1
toolchain=(/workspace/p1544-6afecbd5/repo/.deps/toolchains/*/*/bin)
export PATH="/workspace/newlang-tools/bin:${toolchain[0]}:$PATH"
export ASAN_OPTIONS=detect_leaks=1:halt_on_error=1
export UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1
test "$(git rev-parse HEAD)" = "$pin"
test -z "$(git status --porcelain)"
for mode in address undefined; do
    build="$out/build-$mode"
    configuration=RelWithDebInfo
    if test "$mode" = undefined; then
        configuration=Debug
    fi
    date -u +%FT%TZ > "$out/$mode-start.txt"
    cmake -S . -B "$build" -DNEWLANG_FRONTEND_ONLY=ON -DNEWLANG_SANITIZER="$mode" \
        -DCMAKE_BUILD_TYPE="$configuration" -DCMAKE_C_COMPILER="$(command -v clang)" \
        -DCMAKE_C_FLAGS=-fno-pie -DCMAKE_EXE_LINKER_FLAGS=-no-pie > "$out/$mode-configure.log" 2>&1
    cmake --build "$build" --parallel 3 --target newlangc p2227_observe p2119_owned p694_fault_test \
        > "$out/$mode-build.log" 2>&1
    sha256sum "$build"/{newlangc,p2227_observe,p2119_owned,p694_fault_test} > "$out/$mode-binaries.txt"
    ctest --test-dir "$build" -R '^p(2271|2304)_' --show-only=json-v1 > "$out/$mode-inventory.json"
    status=0
    ctest --test-dir "$build" -R '^p(2271|2304)_' --parallel 2 --output-on-failure \
        > "$out/$mode-ctest.log" 2>&1 || status=$?
    cp "$build/Testing/Temporary/LastTest.log" "$out/$mode-ctest-details.log"
    printf '%s\n' "$status" > "$out/$mode-ctest.status"
    date -u +%FT%TZ > "$out/$mode-end.txt"
    tail -5 "$out/$mode-ctest.log"
    test "$status" -eq 0
    test "$(git rev-parse HEAD)" = "$pin"
done
