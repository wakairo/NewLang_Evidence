#!/bin/bash
set -euo pipefail
rev=${1:?New build directory}
cm=${CMAKE:-cmake}
mkdir "$rev"
cd "$rev"
mkdir sources logs
git init -q compiler
git -C compiler remote add origin https://github.com/wakairo/NewLang_Compiler.git
base=677dd17f97d34cbd6e2dc51e4d7571594906e103
head=9406b6d07eab8873f231646c1707148bc6c278eb
natural=7ac5d7ccd1af31748a9da19ecc8b85e6c4a31ac2
git -C compiler fetch --no-tags --depth=20 origin "$base" "$head" "$natural"
test "$(git -C compiler rev-parse "$base^{tree}")" = 0f08e1c4a8bc2ce56892aa6b72dbb6820a3b33f2
for sha in "$head" "$natural"; do test "$(git -C compiler rev-parse "$sha^{tree}")" = a45188cd374591c1715a809cbcefd188af9dd550; done
for pair in "base:$base" "head:$head"; do
    side=${pair%:*}
    sha=${pair#*:}
    mkdir "sources/$side"
    git -C compiler archive "$sha" | tar -x -C "sources/$side"
    CC=gcc-14 "$cm" -S "sources/$side" -B "build-$side" -DCMAKE_BUILD_TYPE=Release \
       -DNEWLANG_FRONTEND_ONLY=ON >"logs/$side.configure" 2>&1
    "$cm" --build "build-$side" --target newlangc p2199_owned_view --parallel 4 >"logs/$side.build" 2>&1
done
