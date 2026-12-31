#!/bin/bash
set -euo pipefail
out=${1:?New build directory}
cm=${CMAKE:-cmake}
mkdir "$out"
cd "$out"
mkdir sources logs
git init -q compiler
git -C compiler remote add origin https://github.com/wakairo/NewLang_Compiler.git
base=5ecfdb879a070ce7799e14fcbf82bf260c344960
producer=433eedfc28f57312f1c04fab7fe5f99aa011eb0f
candidate=b51abef678038a5425225b9af8ea62fb36c1c83d
merge=45dd267dc1bec5c8a0235fdccebe792030af6fc1
git -C compiler fetch --no-tags --depth=20 origin "$base" "$producer" "$candidate" "$merge"
test "$(git -C compiler rev-parse "$producer^{tree}")" = 549a852f09fcd6c4023b6f6477e75f0c3042746f
for sha in "$candidate" "$merge"; do
    test "$(git -C compiler rev-parse "$sha^{tree}")" = 33abc30c753c5aaab17644d3661d3fcbcdf530e0
done
for pair in "base:$base" "head:$producer" "candidate:$candidate"; do
    side=${pair%:*}
    mkdir "sources/$side"
    git -C compiler archive "${pair#*:}" | tar -x -C "sources/$side"
    CC=gcc-14 "$cm" -S "sources/$side" -B "build-$side" -DCMAKE_BUILD_TYPE=Release \
        -DNEWLANG_FRONTEND_ONLY=ON >"logs/$side.configure" 2>&1
    "$cm" --build "build-$side" --target newlangc --parallel 4 >"logs/$side.build" 2>&1
done
