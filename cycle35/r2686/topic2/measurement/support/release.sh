#!/usr/bin/env bash
set -euo pipefail
umask 077

if [[ $# != 1 || ! "$1" =~ ^[0-9a-f]{40}$ ]]; then
    printf 'Pass the full C RELEASE commit SHA.\n' >&2
    exit 64
fi
release_sha=$1
root=$(cd "$(dirname "$0")/../.." && pwd)
destination="$root/measurement/release-$release_sha"
mkdir -p "$destination"
if [[ -e "$destination/run1" ]]; then
    printf 'A measurement already exists at this SHA. Preserve that run and inspect its record.\n' >&2
    exit 65
fi

checkout="$destination/checkout"
build="$destination/build"
git init -q "$checkout"
git -C "$checkout" fetch --no-tags --depth=1 https://github.com/wakairo/NewLang_Compiler.git "$release_sha"
git -C "$checkout" checkout --detach -q "$release_sha"
test "$(git -C "$checkout" rev-parse HEAD)" = "$release_sha"

export PATH="/workspace/r2686/tools/bin:$PATH"
export CC=gcc-14 CXX=g++-14
cmake -S "$checkout" -B "$build" -G Ninja -DCMAKE_BUILD_TYPE=Release \
    -DBUILD_TESTING=OFF -DNEWLANG_FRONTEND_ONLY=ON >"$destination/configure.log" 2>&1
cmake --build "$build" --target newlangc -j 5 >"$destination/build.log" 2>&1
compiler=$(find "$build" -type f -name newlangc -perm -u=x -print -quit)
test -n "$compiler"
python3 "$root/measurement/support/measure.py" --compiler "$compiler" --checkout "$checkout" \
    --output "$destination/run1" --sha "$release_sha"
