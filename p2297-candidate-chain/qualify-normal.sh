#!/usr/bin/env bash
set -euo pipefail
out=/workspace/scratch/p2297-candidate-chain
tree=34f08858c1be3258941ff87b6ebe453b55ae77b8
toolchain=(/workspace/p1544-6afecbd5/repo/.deps/toolchains/*/*/bin)
export PATH="/workspace/newlang-tools/bin:${toolchain[0]}:$PATH"
test "$(git rev-parse HEAD^{tree})" = "$tree"
test -z "$(git status --porcelain)"
status=0
bash scripts/check-format.sh > "$out/final-format.log" 2>&1 || status=$?
printf '%s\n' "$status" > "$out/final-format.status"
test "$status" -eq 0
status=0
cmake --build ../build --parallel 3 > "$out/final-build.log" 2>&1 || status=$?
printf '%s\n' "$status" > "$out/final-build.status"
test "$status" -eq 0
sha256sum ../build/{newlangc,p2227_observe,p2297_fragment,p2119_owned,p694_fault_test} > "$out/final-compiler-artifacts.sha256.txt"
ctest --test-dir ../build --show-only=json-v1 > "$out/final-ctest-inventory.json"
date -u +%FT%TZ > "$out/final-ctest-start.txt"
status=0
ctest --test-dir ../build --parallel 5 --output-on-failure > "$out/final-ctest.log" 2>&1 || status=$?
date -u +%FT%TZ > "$out/final-ctest-end.txt"
printf '%s\n' "$status" > "$out/final-ctest.status"
test "$status" -eq 0
python3 -B "$out/audit-ctest.py" "$out" > "$out/final-ctest-audit.txt"
test "$(git rev-parse HEAD^{tree})" = "$tree"
tail -4 "$out/final-ctest.log"
