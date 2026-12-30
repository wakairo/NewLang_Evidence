#!/bin/bash
set -euo pipefail
ev=$(cd -- "$(dirname "$0")/.." && pwd)
out=${1:?Pass new build directory}
cm=${CMAKE:-cmake}
mkdir "$out"
cd "$out"
mkdir sources logs
git init -q compiler
git -C compiler remote add origin https://github.com/wakairo/NewLang_Compiler.git
read -r base head < <(awk 'NR <= 2 {printf "%s ", $2} END {print ""}' "$ev/identity.tsv")
git -C compiler fetch --no-tags --depth=80 origin "$base" "$head"
while read -r side sha tree; do
    test "$(git -C compiler rev-parse "$sha^{tree}")" = "$tree"
    if test "$side" = cleanup; then
        git -C compiler merge-base --is-ancestor "$sha" "$head"
        continue
    fi
    mkdir "sources/$side"
    git -C compiler archive "$sha" | tar -x -C "sources/$side"
done <"$ev/identity.tsv"
mkdir sources/observed
git -C compiler archive "$head" | tar -x -C sources/observed
python3 -B "$ev/tools/observe-head.py" sources/observed
for side in base head observed; do
    CC=gcc-14 "$cm" -S "sources/$side" -B "build-$side"         -DCMAKE_BUILD_TYPE=Release -DNEWLANG_FRONTEND_ONLY=ON >"logs/$side.configure" 2>&1
    "$cm" --build "build-$side" --target newlangc p2199_owned_view --parallel 4 >"logs/$side.build" 2>&1
done
