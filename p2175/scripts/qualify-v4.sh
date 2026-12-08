#!/usr/bin/env bash
set -euo pipefail
root=$PWD
base=$1
gate_commit=$2
pin=$3
source_root="$root/source"
out="$root/raw/$4"
record=$(realpath ../p2134-next-caller/run-recorded.sh)
cmake=/workspace/newlang-tools/bin/cmake
ctest=/workspace/newlang-tools/bin/ctest
python=/workspace/newlang-tools/bin/python3
source ../repo/.deps/activate.sh
mkdir "$out"
scratch=$(mktemp -d /dev/shm/p2175-qualification.XXXXXX)
cleanup() {
    rm -rf -- "$scratch"
}
trap cleanup EXIT
export TMPDIR="$scratch/tmp"
mkdir "$TMPDIR" "$scratch/native-libs"
# The cloud host has the system development library's runtime. Keep the
# linker name local to this measurement.
ln -s /usr/lib/x86_64-linux-gnu/libxml2.so.2 "$scratch/native-libs/libxml2.so"
export LIBRARY_PATH="$scratch/native-libs${LIBRARY_PATH:+:$LIBRARY_PATH}"
test "$(git -C "$source_root" rev-parse HEAD)" = "$pin"
test "$(git -C "$source_root" rev-parse "$gate_commit^")" = "$base"
git -C "$source_root" merge-base --is-ancestor "$gate_commit" "$pin"
test "$(git -C "$source_root" rev-parse "$pin^")" = 2da8b4686cde39d89c4f5728505b217c071bbdc0
test "$(git -C "$source_root" diff --name-only "$pin^" "$pin")" = src/semantic_check.c
(cd "$root" && sha256sum -c receipts/stop-safety.sha256) > "$out/predecessor-evidence-check.txt"
git -C "$source_root" diff --binary --full-index "$pin^" "$pin" > "$out/repair-only.diff"
test -z "$(git -C "$source_root" status --porcelain)"
git -C "$source_root" diff --binary --full-index "$base" "$pin" > "$out/full-index.diff"
git -C "$source_root" diff --name-status "$base" "$pin" > "$out/diff-paths"
git -C "$source_root" show -s --format='%H%n%T%n%P' "$pin" > "$out/head.git"
sha256sum "$out/full-index.diff" > "$out/full-index.sha256"
bash "$record" "$out/format" env FORMAT_SUGGESTIONS_PATCH="$out/format-suggestions.patch" \
    bash "$source_root/scripts/check-format.sh"

configure() {
    local loc=$1 tree=$2 build_dir=$3 host=$4 config=$5 sanitizer=$6 frontend=$7
    mkdir -p "$loc/codemodel" "$build_dir/.cmake/api/v1/query"
    touch "$build_dir/.cmake/api/v1/query/codemodel-v2"
    printf '%s\n' "$tree" "$build_dir" > "$loc/paths.txt"
    bash "$record" "$loc/configure" "$cmake" -S "$tree" -B "$build_dir" \
        "-DNEWLANG_FRONTEND_ONLY=$frontend" -DBUILD_TESTING=ON "-DCMAKE_BUILD_TYPE=$config" \
        "-DCMAKE_C_COMPILER=$host" "-DNEWLANG_SANITIZER=$sanitizer" \
        "-DPython3_EXECUTABLE=$python" "-DCMAKE_PROJECT_INCLUDE=$tree/cmake/independent-r-tests-hook.cmake"
    cp "$build_dir/.cmake/api/v1/reply/"*.json "$loc/codemodel/"
    cp "$build_dir/compile_commands.json" "$loc/"
}

inventory() {
    bash "$record" "$1/inventory" "$ctest" --test-dir "$2" --show-only=json-v1
}

build="$scratch/release"
cp -a "$root/raw/qualification/before" "$out/before"
configure "$out/after" "$source_root" "$build" /usr/bin/gcc Release none OFF
bash "$record" "$out/after/build" "$cmake" --build "$build" --parallel 4
inventory "$out/after" "$build"
bash "$record" "$out/impact" "$python" -B "$root/impact-v3.py" \
    "$source_root" "$build" "$out" "$base" "$pin"
bash "$record" "$out/compiler-sha" sha256sum "$build/newlangc" "$build/p2175_owned"
cp "$build/newlangc" "$root/local/newlangc-repaired"
git -C "$source_root" diff --exit-code "$gate_commit" "$pin" -- \
    tests/r-trial8-check-if ':!tests/r-trial8-check-if/observe.c'
mkdir "$out/gate-original"
git -C "$source_root" archive "$gate_commit" tests/r-trial8-check-if |
    tar -xf - -C "$out/gate-original"
bash "$record" "$out/frozen-gate" "$python" -B "$out/gate-original/tests/r-trial8-check-if/run.py" \
    --compiler "$build/newlangc" --include "$source_root/include" \
    --libraries "$build" --cc /usr/bin/gcc --scratch "$scratch"

mkdir "$out/old-c17"
for name in applied-join local-pair nested-change nested-if product-if scalar-continue scalar-return older-field; do
    specimen="$root/first/public/$name.nl"
    if [[ "$name" == older-field ]]; then
        specimen="$out/gate-original/tests/r-trial8-check-if/older-field.nl"
    fi
    bash "$record" "$out/old-c17/$name.base" "$root/local/newlangc-base" "$specimen"
    bash "$record" "$out/old-c17/$name.final" "$build/newlangc" "$specimen"
    test -s "$out/old-c17/$name.final.stdout"
    cmp "$out/old-c17/$name.base.stdout" "$out/old-c17/$name.final.stdout"
    printf '%s generated C matches exact base\n' "$name"
done > "$out/old-c17-byte-equality.txt"
bash "$record" "$out/native-matrix" "$python" -B "$root/native-matrix.py" \
    "$build/newlangc" "$out/native" "$NEWLANG_SDK_ROOT/bin/clang" "$source_root"

bash "$record" "$out/field-scope" "$ctest" --test-dir "$build" -j 3 --output-on-failure \
    -R '^(p713_|p1152_native|p1079_field_if_0|p2175_)'
mkdir "$out/node-emission-control"
bash "$record" "$out/node-emission-control/build" /usr/bin/gcc -std=c17 -Wall -Wextra -Wpedantic -Werror \
    -I "$source_root" -I "$source_root/include" "$root/node-emission-control.c" \
    -Wl,--start-group "$build"/libnewlang_{checked_c_node,semantic,checked,parser,syntax,lexer,source,diagnostic}.a \
    -Wl,--end-group -o "$scratch/node-emission-control"
bash "$record" "$out/node-emission-control/run" "$scratch/node-emission-control" \
    "$source_root"/tests/r-trial8-check-if/{two-normal,mixed-return}.nl \
    "$source_root"/tests/p2175/{two-updates,normal-and-return,return-both-updates}.nl

fault_sweeps() {
    local executable=$1 loc=$2
    mkdir -p "$loc"
    for item in tests/p2175/return-both-updates.nl tests/r-trial8-check-if/mixed-return.nl; do
        local label
        label=$(basename "$item" .nl)
        ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 UBSAN_OPTIONS=halt_on_error=1 \
            bash "$record" "$loc/$label" "$executable" rollback "$source_root/$item"
    done
}
fault_sweeps "$build/p2119_owned" "$out/return-rollback"

mapfile -t focused_targets < "$out/focused-targets.txt"
for sanitizer in address undefined; do
    loc="$out/$sanitizer"
    sanbuild="$scratch/$sanitizer"
    configure "$loc" "$source_root" "$sanbuild" "$NEWLANG_SDK_ROOT/bin/clang" Debug "$sanitizer" ON
    bash "$record" "$loc/build" "$cmake" --build "$sanbuild" --parallel 4 \
        --target "${focused_targets[@]}"
    status=0
    ASAN_OPTIONS=detect_leaks=1 bash "$record" "$loc/ctest" "$ctest" --test-dir "$sanbuild" \
        --tests-from-file "$out/focused.txt" --parallel 3 --output-on-failure \
        --output-junit "$loc/junit.xml" || status=$?
    "$python" -B "$root/count-ctest.py" "$out/focused.txt" "$loc/junit.xml" "$loc/execution.json"
    tail -12 "$loc/ctest.stdout"
    test "$status" -eq 0
    fault_sweeps "$sanbuild/p2119_owned" "$loc/return-rollback"
done
status=0
bash "$record" "$out/ctest" "$ctest" --test-dir "$build" \
    --tests-from-file "$out/selected.txt" --parallel 4 --output-on-failure \
    --output-junit "$out/junit.xml" || status=$?
"$python" -B "$root/count-ctest.py" "$out/selected.txt" "$out/junit.xml" "$out/execution.json"
tail -16 "$out/ctest.stdout"
test "$status" -eq 0
bash "$record" "$out/runtime" strace -f -qq -s 512 -e trace=%file,execve \
    -o "$out/runtime.files" "$ctest" --test-dir "$build" --verbose \
    -R '^(p2175_ordinary_if_edges|p2167_copy_product_join|p634_historical_hash|p605_arithmetic_comparison|p713_if_field_native|p1152_native|p1079_field_if_0)\.'

test "$(git -C "$source_root" rev-parse HEAD)" = "$pin"
test -z "$(git -C "$source_root" status --porcelain)"
