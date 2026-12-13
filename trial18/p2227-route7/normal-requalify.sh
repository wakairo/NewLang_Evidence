#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
head="$(git -C source rev-parse HEAD)"
test "$(cut -d" " -f1 final/identity.txt)" = "$head"
test -z "$(git -C source status --porcelain)"
cmake --build build --parallel 3 >final/normal-build.log 2>&1
ctest --test-dir build --show-only=json-v1 >final/normal-inventory.json
printf '%s\n' "$head" >final/normal-head.txt
sha256sum build/newlangc >final/compiler.sha256
ctest --test-dir build --parallel 4 --output-on-failure \
    --output-junit "$PWD/final/normal.xml" >final/normal.log 2>&1
test "$(git -C source rev-parse HEAD)" = "$head"
tail -4 final/normal.log
