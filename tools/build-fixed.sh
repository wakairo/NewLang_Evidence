#!/bin/bash
set -euo pipefail
ev=$(cd -- "$(dirname "$0")/.." && pwd)
out=${1:?Pass a new build directory}
tool=${CMAKE:-cmake}
mkdir "$out"
cd "$out"
mkdir sources logs
git init -q compiler
git -C compiler remote add origin https://github.com/wakairo/NewLang_Compiler.git
read -r _ sha tree _ <"$ev/identity.tsv"
git -C compiler fetch --no-tags --depth=1 origin "$sha"
test "$(git -C compiler rev-parse "$sha^{tree}")" = "$tree"
for side in base carrier-observed carrier-test-control; do
    mkdir "sources/$side"
    git -C compiler archive "$sha" | tar -x -C "sources/$side"
    args=()
    case "$side" in
        carrier-observed)
            python3 -B "$ev/tools/observe.py" "sources/$side"
            python3 -B "$ev/tools/observe-results.py" "sources/$side"
            args=(-DBUILD_TESTING=OFF)
            ;;
        carrier-test-control)
            python3 -B "$ev/tools/omit-test-seal.py" "sources/$side"
            args=(-DBUILD_TESTING=OFF)
            ;;
    esac
    CC=gcc-14 "$tool" -S "sources/$side" -B "build-$side" -DCMAKE_BUILD_TYPE=Release \
        -DNEWLANG_FRONTEND_ONLY=ON "${args[@]}" >"logs/$side.configure" 2>&1
    "$tool" --build "build-$side" --target newlangc --parallel 4 >"logs/$side.build" 2>&1
done
