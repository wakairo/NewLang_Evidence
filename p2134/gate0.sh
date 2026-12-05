#!/usr/bin/env bash
set -euo pipefail
pin=c97b36ed9d8245efb258eb387bb9baafb87a30df
root="$PWD"
record="$root/run-recorded.sh"
cmake=$(realpath ../p1863-repair-af098e9f/tools/cmake/data/bin/cmake)
clang=$(realpath ../repo/.deps/toolchains/debian-13-x86_64-7c9921be7919a10d/newlang-llvm-23.1.3-linux-x64/bin/clang)
scratch=$(mktemp -d /dev/shm/p2134-gate0.XXXXXX)
trap 'rm -rf -- "$scratch"' EXIT
raw="$root/raw/gate0"
mkdir "$raw" "$scratch/src" "$scratch/temp"
export TMPDIR="$scratch/temp"
sha256sum -c controls/FIRST.sha256
git -C ../repo archive "$pin" CMakeLists.txt cmake include src tests | tar -x -C "$scratch/src"
git -C ../repo show -s --format='%H%n%T%n%P' "$pin" > "$raw/pin"
bash "$record" "$raw/configure" "$cmake" -S "$scratch/src" -B "$scratch/build" -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=/usr/bin/gcc
bash "$record" "$raw/build" "$cmake" --build "$scratch/build" --parallel 4 --target newlangc
sha256sum "$scratch/build/newlangc" > "$raw/compiler-sha256"
bash "$record" "$raw/measure" python3 "$root/measure-first.py" "$scratch/build/newlangc" "$scratch/src/tests/p2058/run.py" "$raw" "$clang" "$scratch/temp" gate0
(cd "$raw" && sha256sum -- *) > "$root/raw/gate0.sha256"
cat "$raw/measure.stdout"
