#!/bin/bash
set -euo pipefail
ev=$(cd -- "$(dirname "$0")/.." && pwd)
out=${1:?New build directory}
cm=${CMAKE:-cmake}
mkdir "$out"
cd "$out"
mkdir sources logs
git init -q compiler
git -C compiler remote add origin https://github.com/wakairo/NewLang_Compiler.git
head=70a2ebe68041662039d129723578845e6eb7a626
previous=5526400711aba422fbb3b2fbe3ca6f7d421cc391
base=9f28497f0b37a52d7af1ddf74085bb57521ac3e1
merge=218b06da80230b9f51f5f8fd534b83c480508e6c
git -C compiler fetch --no-tags --depth=18 origin "$head" "$base" "$merge"
for id in "$head" "$merge"; do
    test "$(git -C compiler rev-parse "$id^{tree}")" = 1eddf197ccd5606e2e5b7d301abcba629b2b5a85
done
test "$(git -C compiler rev-parse "$head^")" = "$previous"
test "$(git -C compiler diff --name-only "$previous" "$head")" = tests/p2557/after_calls.py
for side in head observed; do
    mkdir "sources/$side"
    git -C compiler archive "$head" | tar -x -C "sources/$side"
    if test "$side" = observed; then
        (cd "sources/$side" && patch -p1 <"$ev/tools/public-observe.patch")
        python3 -B "$ev/tools/owner-observer.py" "sources/$side"
    fi
    CC=gcc-14 "$cm" -S "sources/$side" -B "build-$side" -DCMAKE_BUILD_TYPE=Release \
        -DNEWLANG_FRONTEND_ONLY=ON >"logs/$side.configure" 2>&1
    "$cm" --build "build-$side" --target newlangc --parallel 4 >"logs/$side.build" 2>&1
done
if test "${CHECKER_ASAN:-0}" = 1; then
    cc=$(command -v "${CLANG:-clang-19}")
    CC="$cc" "$cm" -S sources/head -B build-head-asan -DCMAKE_BUILD_TYPE=Release \
       -DNEWLANG_FRONTEND_ONLY=ON -DNEWLANG_SANITIZER=address >logs/asan.configure 2>&1
    "$cm" --build build-head-asan --target newlangc --parallel 4 >logs/asan.build 2>&1
fi
