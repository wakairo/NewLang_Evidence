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
head=4375d52ab04bcd88f852394fa8805aa05f64c6b1
base=9f28497f0b37a52d7af1ddf74085bb57521ac3e1
merge=b9028c7f5df96c13418441f3426b62c6907328f9
git -C compiler fetch --no-tags --depth=16 origin "$head" "$base" "$merge"
for id in "$head" "$merge"; do
    test "$(git -C compiler rev-parse "$id^{tree}")" = 4714ca3b5564bbac2d34ec1eaa50e566d021f841
done
test "$(git -C compiler rev-parse "$base^{tree}")" = f2c2673a3668f1a3439213428634b4323179c8fb
for pair in "head:$head" "base:$base" "observed:$head"; do
    side=${pair%:*}
    mkdir "sources/$side"
    git -C compiler archive "${pair#*:}" | tar -x -C "sources/$side"
    if test "$side" = observed; then
        python3 -B "$ev/tools/observe-plan.py" "sources/$side"
    fi
    CC=gcc-14 "$cm" -S "sources/$side" -B "build-$side" -DCMAKE_BUILD_TYPE=Release \
        -DNEWLANG_FRONTEND_ONLY=ON >"logs/$side.configure" 2>&1
    "$cm" --build "build-$side" --target newlangc p2199_owned_view --parallel 4 >"logs/$side.build" 2>&1
done
