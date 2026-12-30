#!/bin/bash
set -euo pipefail
ev=$(cd -- "$(dirname "$0")/.." && pwd)
out=${1:?Pass a new output directory}
cmake_tool=${CMAKE:-cmake}
mkdir "$out"
cd "$out"
mkdir -p sources logs
git init -q compiler
git -C compiler remote add origin https://github.com/wakairo/NewLang_Compiler.git
mapfile -t refs < <(cut -d' ' -f2 "$ev/identity.tsv")
git -C compiler fetch --no-tags --depth=8 origin "${refs[@]}"
while read -r name sha tree parent second_parent; do
    test "$(git -C compiler rev-parse "$sha^{tree}")" = "$tree"
    if test "$parent" != -; then
        test "$(git -C compiler rev-parse "$sha^")" = "$parent"
        if test -n "$second_parent"; then test "$(git -C compiler rev-parse "$sha^2")" = "$second_parent"; fi
    fi
    mkdir "sources/$name"
    git -C compiler archive "$sha" | tar -x -C "sources/$name"
    CC=gcc-14 "$cmake_tool" -S "sources/$name" -B "build-$name" \
        -DCMAKE_BUILD_TYPE=Release -DNEWLANG_FRONTEND_ONLY=ON >"logs/$name.configure.log" 2>&1
    "$cmake_tool" --build "build-$name" --target newlangc --parallel 4 >"logs/$name.build.log" 2>&1
done <"$ev/identity.tsv"
git -C compiler merge-base --is-ancestor 0a4864c91a5b9d7176f55df9ffaa9de554be9e1d a7dc21b74e6f49f0b452017469c533a5fdce7d38
