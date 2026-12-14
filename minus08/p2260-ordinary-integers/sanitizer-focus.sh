#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mode=$1
source=${2:-source}
record=${3:-$mode}
cfg="$PWD/${4:-$record}"
export PATH="/workspace/newlang-tools/bin:/workspace/p1544-6afecbd5/repo/.deps/toolchains/debian-13-x86_64-7c9921be7919a10d/newlang-llvm-23.1.3-linux-x64/bin:$PATH"
export LC_ALL=C ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1
mkdir -p "$cfg/tmp"
export TMPDIR="$cfg/tmp"
git -C "$source" show -s --format='%H %T %P' >"evidence/$record-head.txt"
cmake -S "$source" -B "$cfg" -DNEWLANG_FRONTEND_ONLY=ON -DCMAKE_BUILD_TYPE=Debug \
    "-DNEWLANG_SANITIZER=$mode" "-DCMAKE_C_COMPILER=$(command -v clang)" >"evidence/$record-configure.log" 2>&1
cmake --build "$cfg" --parallel 2 --target newlangc p2227_observe p2234_owned p733_driver_test \
    >"evidence/$record-build.log" 2>&1
sha256sum "$cfg"/{newlangc,p2227_observe,p2234_owned,p733_driver_test} >"evidence/$record-binaries.sha256"
ctest --test-dir "$cfg" --output-junit "$PWD/evidence/$record-focus.xml" --output-on-failure \
    -R '^(p2260_ordinary_integer|p2234_guarded_division)\.integration$' >"evidence/$record-focus.log" 2>&1
"$cfg/p733_driver_test" oom "$PWD/$source/tests/p2260/field.pank" >"evidence/$record-oom.log" 2>&1
tail -n 8 "evidence/$record-focus.log"
cat "evidence/$record-oom.log"
