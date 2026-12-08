#!/usr/bin/env bash
set -euo pipefail
root=$PWD
base=$1
pin=$2
source="$root/source"
out="$root/raw/qualification"
repo=$(realpath ../repo)
record=$(realpath ../p2134-next-caller/run-recorded.sh)
cmake=/workspace/newlang-tools/bin/cmake
ctest=/workspace/newlang-tools/bin/ctest
python=/workspace/newlang-tools/bin/python3
sdk=$(dirname "$(find ../repo/.deps/toolchains -type f -name clang-format -print -quit)")
sdk=$(realpath "$sdk")
export PATH="$sdk:$PATH"
mkdir "$out"
scratch=$(mktemp -d /dev/shm/p2167-qualification.XXXXXX)
base_source="$scratch/before-source"
cleanup() {
    if [[ -f "$base_source/.git" ]]; then
        git -C "$repo" worktree remove "$base_source"
    fi
    rm -rf -- "$scratch"
}
trap cleanup EXIT
export TMPDIR="$scratch/tmp"
mkdir "$TMPDIR"
test "$(git -C "$source" rev-parse HEAD)" = "$pin"
test "$(git -C "$source" rev-parse HEAD^)" = "$base"
test -z "$(git -C "$source" status --porcelain)"
bash "$record" "$out/base-worktree" git -C "$repo" worktree add --detach "$base_source" "$base"

configure() {
    local loc=$1 tree=$2 build_dir=$3 host=$4 config=$5 sanitizer=$6
    mkdir -p "$loc/codemodel" "$build_dir/.cmake/api/v1/query"
    touch "$build_dir/.cmake/api/v1/query/codemodel-v2"
    printf '%s\n' "$tree" "$build_dir" > "$loc/paths.txt"
    bash "$record" "$loc/configure" "$cmake" -S "$tree" -B "$build_dir" \
        -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=ON "-DCMAKE_BUILD_TYPE=$config" \
        "-DCMAKE_C_COMPILER=$host" "-DNEWLANG_SANITIZER=$sanitizer" \
        "-DPython3_EXECUTABLE=$python" "-DCMAKE_PROJECT_INCLUDE=$tree/cmake/independent-r-tests-hook.cmake"
    cp "$build_dir/.cmake/api/v1/reply/"*.json "$loc/codemodel/"
    cp "$build_dir/compile_commands.json" "$loc/"
}

inventory() {
    bash "$record" "$1/inventory" "$ctest" --test-dir "$2" --show-only=json-v1
}

before_build="$scratch/before-build"
build="$scratch/release"
configure "$out/before" "$base_source" "$before_build" /usr/bin/gcc Release none
bash "$record" "$out/before/build" "$cmake" --build "$before_build" --parallel 4
inventory "$out/before" "$before_build"
configure "$out/after" "$source" "$build" /usr/bin/gcc Release none
bash "$record" "$out/after/build" "$cmake" --build "$build" --parallel 4
inventory "$out/after" "$build"
bash "$record" "$out/impact" "$python" -B "$root/impact.py" \
    "$source" "$build" "$out" "$base" "$pin"
bash "$record" "$out/compiler-sha" sha256sum "$build/newlangc" "$build/p2167_owned"
cp "$build/newlangc" "$root/local/newlangc-candidate"

mapfile -t selected < "$out/selected.txt"
mapfile -t focused_targets < "$out/focused-targets.txt"
test "${#selected[@]}" -gt 1000
count_script=$(realpath ../p2163-history-current/count-ctest.py)
status=0
bash "$record" "$out/ctest" "$ctest" --test-dir "$build" \
    --tests-from-file "$out/selected.txt" --parallel 4 --output-on-failure \
    --output-junit "$out/junit.xml" || status=$?
"$python" -B "$count_script" "$out/selected.txt" "$out/junit.xml" "$out/execution.json"
tail -18 "$out/ctest.stdout"
test "$status" -eq 0
bash "$record" "$out/runtime" strace -f -qq -s 512 -e trace=%file,execve \
    -o "$out/runtime.files" "$ctest" --test-dir "$build" --verbose \
    -R '^(p2167_copy_product_join|p2167_copy_product_join_rollback|p634_historical_hash|p605_arithmetic_comparison)\.'

for sanitizer in address undefined; do
    loc="$out/$sanitizer"
    sanbuild="$scratch/$sanitizer"
    configure "$loc" "$source" "$sanbuild" "$sdk/clang" Debug "$sanitizer"
    bash "$record" "$loc/build" "$cmake" --build "$sanbuild" --parallel 4 \
        --target "${focused_targets[@]}"
    status=0
    bash "$record" "$loc/ctest" "$ctest" --test-dir "$sanbuild" \
        --tests-from-file "$out/focused.txt" --parallel 3 --output-on-failure \
        --output-junit "$loc/junit.xml" || status=$?
    "$python" -B "$count_script" "$out/focused.txt" "$loc/junit.xml" "$loc/execution.json"
    tail -12 "$loc/ctest.stdout"
    test "$status" -eq 0
done
test "$(git -C "$source" rev-parse HEAD)" = "$pin"
test -z "$(git -C "$source" status --porcelain)"
