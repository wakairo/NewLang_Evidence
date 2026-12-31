#!/bin/bash
set -euo pipefail
out=${1:?New build directory}
cm=${CMAKE:-cmake}
jobs=${JOBS:-4}
base=433eedfc28f57312f1c04fab7fe5f99aa011eb0f
head=153e374e3817baf7fd973155c5ed95f81e603bf3
mkdir "$out"
cd "$out"
mkdir sources logs
git init -q compiler
git -C compiler remote add origin https://github.com/wakairo/NewLang_Compiler.git
git -C compiler fetch --no-tags --depth=2 origin "$base" "$head"
test "$(git -C compiler rev-parse "$base^{tree}")" = 549a852f09fcd6c4023b6f6477e75f0c3042746f
test "$(git -C compiler rev-parse "$head^{tree}")" = 0bee9c65e8e351f95386f3d0c9a66a3dceb85c17
test "$(git -C compiler rev-parse "$head^")" = "$base"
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
