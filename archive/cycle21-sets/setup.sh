#!/bin/bash
# setup.sh COMPILER-REPO WORK SHA..: everything that closing.sh needs, from public commits alone (gcc-14, clang, cmake, ninja; about 2 minutes).
# WORK/bin (put it first in PATH), WORK/sets, WORK/C, WORK/r18..r21, WORK/newlangc-SHA for each SHA. The private drafts of test D are not included.
set -eu; E=$(cd "$(dirname "$0")/../.." && pwd); R=$(cd "$1" && pwd); mkdir -p "$2"; W=$(cd "$2" && pwd); shift 2
mkdir -p "$W/bin"; for l in cc:gcc-14 gcc:gcc-14 g++:g++-14; do ln -sf "$(command -v ${l#*:})" "$W/bin/${l%%:*}"; done; export PATH=$W/bin:$PATH
out(){ rm -rf "$3"; mkdir -p "$3"; git -C "$1" archive "$2" | tar x -C "$3"; }
git -C "$E" fetch -q origin 'refs/heads/archive/*:refs/remotes/origin/archive/*'
out "$E" 8465a196 "$W/r18"; out "$E" 829ee63b "$W/r19"; out "$E" 52fa884228af "$W/r20"; out "$E" 8d3cd31cfe51 "$W/r21"; out "$R" 64ecc574 "$W/main-64ecc574"
python3 "$E/archive/cycle21-sets/five.py" sets "$W/r18" "$W/r19" "$W/r20" "$W/sets"; (cd "$E/archive/cycle20-summary" && python3 corpus.py "$W/C" "$W/main-64ecc574" "$W/r18" "$W/r19")
for s in good bad editing limits; do cmp "$W/sets/$s/LIST.tsv" "$E/archive/cycle21-sets/results/$s-LIST.tsv" && echo "$s: the same as the published list"; done
echo "c2db4d2d4caebc17089be2e70d0b71ca4fcee09f6b1868061ae7e4d3085d41a5  $W/C/LIST.tsv" | sha256sum -c
for h; do out "$R" "$h" "$W/src-$h"; cmake -G Ninja -S "$W/src-$h" -B "$W/b-$h" -DCMAKE_BUILD_TYPE=Release -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_C_COMPILER="$W/bin/cc" > /dev/null; ninja -C "$W/b-$h" newlangc | tail -1; cp "$W/b-$h/newlangc" "$W/newlangc-$h"; done
