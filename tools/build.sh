#!/bin/bash
set -euo pipefail
out=${1:?New build directory}
cm=${CMAKE:-cmake}
mkdir "$out"
cd "$out"
mkdir sources logs
git init -q compiler
git -C compiler remote add origin https://github.com/wakairo/NewLang_Compiler.git
prev=9406b6d07eab8873f231646c1707148bc6c278eb
head=79541b5cbd96fc00486ea168d9438142c9bd06c9
merge=5423ab0e51cc399dcfa726f8e82c604b9d3fcf37
git -C compiler fetch --no-tags --depth=12 origin "$prev" "$head" "$merge"
for id in "$head" "$merge"; do
    test "$(git -C compiler rev-parse "$id^{tree}")" = f2c2673a3668f1a3439213428634b4323179c8fb
done
test "$(git -C compiler rev-parse "$prev^{tree}")" = a45188cd374591c1715a809cbcefd188af9dd550
git -C compiler merge-base --is-ancestor "$prev" "$head"
for pair in "prev:$prev" "head:$head"; do
    side=${pair%:*}
    mkdir "sources/$side"
    git -C compiler archive "${pair#*:}" | tar -x -C "sources/$side"
    CC=gcc-14 "$cm" -S "sources/$side" -B "build-$side" -DCMAKE_BUILD_TYPE=Release \
        -DNEWLANG_FRONTEND_ONLY=ON >"logs/$side.configure" 2>&1
    "$cm" --build "build-$side" --target newlangc p2199_owned_view --parallel 4 >"logs/$side.build" 2>&1
done
