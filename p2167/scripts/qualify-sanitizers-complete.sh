#!/usr/bin/env bash
set -euo pipefail
root=$PWD
source="$root/source-v2"
out="$root/raw/qualification-v2"
mode=$1
workers=$2
record=$(realpath ../p2134-next-caller/run-recorded.sh)
cmake=/workspace/newlang-tools/bin/cmake
ctest=/workspace/newlang-tools/bin/ctest
python=/workspace/newlang-tools/bin/python3
sdk=$(dirname "$(find ../repo/.deps/toolchains -type f -name clang-format -print -quit)")
sdk=$(realpath "$sdk")
export PATH="$sdk:$PATH"
pin=2148553fc72dada33c0dad6899ea630533b676bc
test "$(git -C "$source" rev-parse HEAD)" = "$pin"
test -z "$(git -C "$source" status --porcelain)"
test "$(cat "$out/ctest.status")" = 0
scratch=$(mktemp -d "/dev/shm/p2167-$mode.XXXXXX")
trap 'rm -rf -- "$scratch"' EXIT
export TMPDIR="$scratch/tmp"
mkdir "$TMPDIR"
build="$scratch/build"

case "$mode" in
    runtime)
        loc="$out/runtime-build"
        mapfile -t targets < <(printf '%s\n' newlangc p2119_owned p605_public_probe p634_ended_root_gate)
        host=/usr/bin/gcc
        config=Release
        sanitizer=none
        ;;
    address|undefined)
        loc="$out/$mode-complete"
        mapfile -t targets < "$out/focused-targets-complete.txt"
        host="$sdk/clang"
        config=Debug
        sanitizer="$mode"
        ;;
    *) exit 2 ;;
esac

mkdir "$loc" "$build"
bash "$record" "$loc/configure" "$cmake" -S "$source" -B "$build" \
    -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=ON "-DCMAKE_BUILD_TYPE=$config" \
    "-DCMAKE_C_COMPILER=$host" "-DNEWLANG_SANITIZER=$sanitizer" \
    "-DPython3_EXECUTABLE=$python" "-DCMAKE_PROJECT_INCLUDE=$source/cmake/independent-r-tests-hook.cmake"
bash "$record" "$loc/build" "$cmake" --build "$build" --parallel "$workers" --target "${targets[@]}"
bash "$record" "$loc/compiler-sha" sha256sum "$build/newlangc"
if [[ "$mode" == runtime ]]; then
    bash "$record" "$out/runtime" strace -f -qq -s 512 -e trace=%file,execve \
        -o "$out/runtime.files" "$ctest" --test-dir "$build" --verbose \
        -R '^(p2167_copy_product_join|p2167_copy_product_join_rollback|p634_historical_hash|p605_arithmetic_comparison)\.'
    tail -8 "$out/runtime.stdout"
else
    status=0
    bash "$record" "$loc/ctest" "$ctest" --test-dir "$build" \
        --tests-from-file "$out/focused.txt" --parallel "$workers" --output-on-failure \
        --output-junit "$loc/junit.xml" || status=$?
    "$python" -B "$(realpath ../p2163-history-current/count-ctest.py)" \
        "$out/focused.txt" "$loc/junit.xml" "$loc/execution.json"
    tail -10 "$loc/ctest.stdout"
    test "$status" -eq 0
fi
test "$(git -C "$source" rev-parse HEAD)" = "$pin"
test -z "$(git -C "$source" status --porcelain)"
