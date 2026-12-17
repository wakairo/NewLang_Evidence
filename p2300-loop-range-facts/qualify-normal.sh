#!/usr/bin/env bash
set -euo pipefail
out=/workspace/scratch/p2300
expected=$1
toolchain=(/workspace/p1544-6afecbd5/repo/.deps/toolchains/*/*/bin)
export PATH="/workspace/newlang-tools/bin:${toolchain[0]}:$PATH"
test "$(git rev-parse HEAD)" = "$expected"
test -z "$(git status --porcelain)"
git show -s --format='HEAD %H%nTREE %T%nPARENTS %P' HEAD > "$out/final-tree-pin.txt"
df -B1 . > "$out/final-disk-start.txt"
df -Pi . >> "$out/final-disk-start.txt"
status=0
bash scripts/check-format.sh > "$out/final-format.log" 2>&1 || status=$?
printf '%s\n' "$status" > "$out/final-format.status"
test "$status" -eq 0
cmake -S . -B ../build -DNEWLANG_FRONTEND_ONLY=ON > "$out/final-configure.log" 2>&1 || status=$?
printf '%s\n' "$status" > "$out/final-configure.status"
test "$status" -eq 0
cmake --build ../build --parallel 4 > "$out/final-build.log" 2>&1 || status=$?
printf '%s\n' "$status" > "$out/final-build.status"
test "$status" -eq 0
sha256sum ../build/{newlangc,p2227_observe,p1217_observe,p2297_fragment,p2119_owned,p694_fault_test} \
    > "$out/final-compiler-artifacts.sha256.txt"
ctest --test-dir ../build --show-only=json-v1 > "$out/final-ctest-inventory.json"
date -u +%FT%TZ > "$out/final-ctest-start.txt"
ctest --test-dir ../build --parallel 4 --output-on-failure > "$out/final-ctest.log" 2>&1 || status=$?
date -u +%FT%TZ > "$out/final-ctest-end.txt"
printf '%s\n' "$status" > "$out/final-ctest.status"
tail -10 "$out/final-ctest.log"
test "$status" -eq 0
python3 -B "$out/audit-ctest.py" "$out" > "$out/final-ctest-audit.txt"
test "$(git rev-parse HEAD)" = "$expected"
test -z "$(git status --porcelain)"
df -B1 . > "$out/final-disk-end.txt"
df -Pi . >> "$out/final-disk-end.txt"
