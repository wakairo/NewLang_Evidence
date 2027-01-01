#!/bin/bash
set -euo pipefail
out=${1:?New build directory}
cm=${CMAKE:-cmake}
jobs=${JOBS:-4}
base=e1cfa1601f5236eb8a11ca0c98b0ef37f94c6fff
head=ab00de0b032039528d1f328e5fe7a4d7cab9d055
merge=d36dc3e8df409de69887ae85be9e82dca1ad9472
old_base=433eedfc28f57312f1c04fab7fe5f99aa011eb0f
old_head=153e374e3817baf7fd973155c5ed95f81e603bf3
mkdir "$out"
cd "$out"
mkdir sources logs
git init -q compiler
git -C compiler remote add origin https://github.com/wakairo/NewLang_Compiler.git
git -C compiler fetch --no-tags --depth=2 origin "$base" "$head" "$merge" "$old_base" "$old_head"
test "$(git -C compiler rev-parse "$base^{tree}")" = 33abc30c753c5aaab17644d3661d3fcbcdf530e0
for sha in "$head" "$merge"; do
    test "$(git -C compiler rev-parse "$sha^{tree}")" = 1573e71bc32818179faaa1e5fb592e97a06e9938
done
test "$(git -C compiler rev-parse "$head^1")" = "$old_head"
test "$(git -C compiler rev-parse "$head^2")" = "$base"
test "$(git -C compiler rev-parse "$merge^1")" = "$base"
test "$(git -C compiler rev-parse "$merge^2")" = "$head"
git -C compiler diff "$old_base" "$old_head" | git patch-id --stable | cut -d' ' -f1 >logs/old.patch-id
git -C compiler diff "$base" "$head" | git patch-id --stable | cut -d' ' -f1 >logs/new.patch-id
cmp logs/old.patch-id logs/new.patch-id
test "$(cat logs/new.patch-id)" = cd59388516d5bc015d10e3ad718b5e8d3c8ed79f
for item in "base:$base" "head:$head"; do
    side=${item%:*}
    source=$PWD/sources/$side
    mkdir "$source"
    git -C compiler archive "${item#*:}" | tar -x -C "$source"
    CC=gcc-14 "$cm" -S "$source" -B "build-$side" -DCMAKE_BUILD_TYPE=Release \
        -DNEWLANG_FRONTEND_ONLY=ON >"logs/$side.configure" 2>&1
done
"$cm" --build build-base --target newlangc --parallel "$jobs" >logs/base.build 2>&1 &
base_job=$!
"$cm" --build build-head --target newlangc --parallel "$jobs" >logs/head.build 2>&1 &
head_job=$!
wait "$base_job"
wait "$head_job"
