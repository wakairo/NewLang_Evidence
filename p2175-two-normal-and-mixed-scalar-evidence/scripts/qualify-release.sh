#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "$0")"
umask 077
source ../source/.deps/activate.sh
export PATH="/workspace/newlang-tools/bin:$PATH"
export LIBRARY_PATH="/tmp/p2175-metadata-libs.aVQz1r${LIBRARY_PATH:+:$LIBRARY_PATH}"
src="$PWD/source"
read -r head tree parent < raw/candidate.git
test "$head" = cdb458e70a6ceb41c99a9aa06520246df4a3fca5
test "$(git -C "$src" rev-parse HEAD)" = "$head"
test -z "$(git -C "$src" status --porcelain)"
raw="$PWD/raw/${head:0:7}"
prior="$PWD/../return-scalar-repair/raw/51441b5"
build=$(mktemp -d /tmp/p2175-complete-scalar-release.XXXXXX)
printf '%s\n' "$build" > "$raw/release-path.txt"
mkdir -p "$build/.cmake/api/v1/query"
touch "$build/.cmake/api/v1/query/codemodel-v2"
cmake -S "$src" -B "$build" -DNEWLANG_FRONTEND_ONLY=OFF -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_C_COMPILER=/usr/bin/gcc -DCMAKE_CXX_COMPILER=/usr/bin/g++ \
    -DPython3_EXECUTABLE=/workspace/newlang-tools/bin/python3 \
    "-DCMAKE_PROJECT_INCLUDE=$src/cmake/independent-r-tests-hook.cmake" \
    > "$raw/release-configure.log" 2>&1
status=0
cmake --build "$build" --parallel 4 > "$raw/release-build.log" 2>&1 || status=$?
printf '%s\n' "$status" > "$raw/release-build.status"
test "$status" = 0
sha256sum "$build/newlangc" "$build/p2175_owned" "$build/p990_oom" > "$raw/release-binary.sha256"
ctest --test-dir "$build" --show-only=json-v1 > "$raw/release-inventory.json"
python3 -B impact.py "$src" "$build" "$raw" "$prior/release-inventory.json" \
    "$prior/sanitizer-tests.txt" > "$raw/impact.log" 2>&1
cmp "$raw/sanitizer-tests.txt" "$raw/sanitizer-preselection-tests.txt"
cmp "$raw/sanitizer-targets.txt" "$raw/sanitizer-preselection-targets.txt"
jq -r '.tests[].name' "$raw/release-inventory.json" > "$raw/release-tests.txt"
date -u +%FT%TZ > "$raw/release-ctest-start.txt"
status=0
ctest --test-dir "$build" --parallel 2 --no-tests=error --output-on-failure \
    --output-junit "$raw/release-junit.xml" > "$raw/release-ctest.log" 2>&1 || status=$?
printf '%s\n' "$status" > "$raw/release-ctest.status"
date -u +%FT%TZ > "$raw/release-ctest-finish.txt"
python3 -B ../count-ctest.py "$raw/release-tests.txt" "$raw/release-junit.xml" \
    "$raw/release-execution.json"
exit "$status"
