#!/usr/bin/env bash
set -euo pipefail
out=/workspace/scratch/p2300
expected=$1
toolchain=(/workspace/p1544-6afecbd5/repo/.deps/toolchains/*/*/bin)
export PATH="/workspace/newlang-tools/bin:${toolchain[0]}:$PATH"
export ASAN_OPTIONS=detect_leaks=1:halt_on_error=1
export UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1
test "$(git rev-parse HEAD)" = "$expected"
test -z "$(git status --porcelain)"
test "$(cat "$out/final-ctest.status")" = 0
test -s "$out/final-ctest-audit.txt"
for mode in address undefined; do
    build="$out/build-$mode"
    test ! -e "$build"
    git show -s --format='HEAD %H%nTREE %T%nPARENTS %P' HEAD > "$out/$mode-pin.txt"
    date -u +%FT%TZ > "$out/$mode-start.txt"
    status=0
    cmake -S . -B "$build" -DNEWLANG_FRONTEND_ONLY=ON -DNEWLANG_SANITIZER="$mode" \
        -DCMAKE_BUILD_TYPE=RelWithDebInfo -DCMAKE_C_COMPILER="$(command -v clang)" \
        -DCMAKE_C_FLAGS=-fno-pie -DCMAKE_EXE_LINKER_FLAGS=-no-pie \
        > "$out/$mode-configure.log" 2>&1 || status=$?
    printf '%s\n' "$status" > "$out/$mode-configure.status"
    test "$status" -eq 0
    cmake --build "$build" --parallel 2 --target newlangc p2227_observe \
        p1217_observe p2119_owned p694_fault_test p2297_fragment \
        > "$out/$mode-build.log" 2>&1 || status=$?
    printf '%s\n' "$status" > "$out/$mode-build.status"
    test "$status" -eq 0
    sha256sum "$build"/{newlangc,p2227_observe,p1217_observe,p2297_fragment,p2119_owned,p694_fault_test} \
        > "$out/$mode-binaries.sha256.txt"
    ctest --test-dir "$build" -R '^p(2287|2290|2297|2300)_' --show-only=json-v1 > "$out/$mode-inventory.json"
    ctest --test-dir "$build" -R '^p(2287|2290|2297|2300)_' --parallel 2 --output-on-failure \
        > "$out/$mode-ctest.log" 2>&1 || status=$?
    cp "$build/Testing/Temporary/LastTest.log" "$out/$mode-ctest-detail.log"
    printf '%s\n' "$status" > "$out/$mode-ctest.status"
    date -u +%FT%TZ > "$out/$mode-end.txt"
    tail -6 "$out/$mode-ctest.log"
    test "$status" -eq 0
    test "$(git rev-parse HEAD)" = "$expected"
done
