#!/bin/bash
set -euo pipefail
ev=$(cd -- "$(dirname "$0")/.." && pwd)
out=${1:?Pass a new build directory}
cm=${CMAKE:-cmake}
mkdir "$out"
cd "$out"
mkdir sources logs
git init -q compiler
git -C compiler remote add origin https://github.com/wakairo/NewLang_Compiler.git
read -r _ sha tree _ <"$ev/identity.tsv"
git -C compiler fetch --no-tags --depth=1 origin "$sha"
test "$(git -C compiler rev-parse "$sha^{tree}")" = "$tree"
for side in main observed; do
    mkdir "sources/$side"
    git -C compiler archive "$sha" | tar -x -C "sources/$side"
    if test "$side" = observed; then
        python3 -B "$ev/tools/trace-and-controls.py" "sources/$side"
        python3 -B "$ev/tools/observe-publication.py" "sources/$side"
    fi
    CC=gcc-14 "$cm" -S "sources/$side" -B "build-$side" -DCMAKE_BUILD_TYPE=Release \
       -DNEWLANG_FRONTEND_ONLY=ON >"logs/$side.configure" 2>&1
    "$cm" --build "build-$side" --target newlangc --parallel 4 >"logs/$side.build" 2>&1
done
