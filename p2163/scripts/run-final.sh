#!/usr/bin/env bash
set -euo pipefail
root=$PWD
pin=$1
mode=$2
workers=$3
repo=$(realpath ../repo)
record=$(realpath ../p2134-next-caller/run-recorded.sh)
sdk=$(realpath ../repo/.deps/toolchains/debian-13-x86_64-7c9921be7919a10d/newlang-llvm-23.1.3-linux-x64/bin)
cmake=/workspace/newlang-tools/bin/cmake
ctest=/workspace/newlang-tools/bin/ctest
python=/workspace/newlang-tools/bin/python3
case "$mode" in
    release) host=/usr/bin/gcc; sanitizer=none; config=Release; targets=()
             selection="$root/raw/full/selected.txt" ;;
    asan) host="$sdk/clang"; sanitizer=address; config=Debug
          selection="$root/raw/full/focused.txt"
          mapfile -t roots < "$root/raw/full/focused-targets-qualified.txt"
          targets=(--target "${roots[@]}") ;;
    ubsan) host="$sdk/clang"; sanitizer=undefined; config=Debug
           selection="$root/raw/full/focused.txt"
           mapfile -t roots < "$root/raw/full/focused-targets-qualified.txt"
           targets=(--target "${roots[@]}") ;;
    *) exit 2 ;;
esac
out="$root/raw/final-$mode"
mkdir "$out"
scratch=$(mktemp -d "/dev/shm/p2163-$mode.XXXXXX")
source="$scratch/source"
build="$scratch/build"
cleanup() {
    if [[ -f "$source/.git" ]]; then
        git -C "$repo" worktree remove "$source"
    fi
    rm -rf -- "$scratch"
}
trap cleanup EXIT
export PATH="$sdk:$PATH" TMPDIR="$scratch/tmp"
mkdir "$TMPDIR"
bash "$record" "$out/worktree" git -C "$repo" worktree add --detach "$source" "$pin"
bash "$record" "$out/pin" git -C "$source" show -s --format='%H%n%T%n%P'
bash "$record" "$out/configure" "$cmake" -S "$source" -B "$build" \
    -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=ON "-DCMAKE_BUILD_TYPE=$config" \
    "-DCMAKE_C_COMPILER=$host" "-DNEWLANG_SANITIZER=$sanitizer" \
    "-DPython3_EXECUTABLE=$python" "-DCMAKE_PROJECT_INCLUDE=$source/cmake/independent-r-tests-hook.cmake"
bash "$record" "$out/build" "$cmake" --build "$build" --parallel "$workers" "${targets[@]}"
bash "$record" "$out/compiler-sha" sha256sum "$build/newlangc" "$build/p605_public_probe"
bash "$record" "$out/inventory" "$ctest" --test-dir "$build" \
    --tests-from-file "$selection" --show-only=json-v1
jq -r '.tests[].name' "$out/inventory.stdout" | sort > "$out/registered.txt"
sort "$selection" | cmp - "$out/registered.txt"
status=0
bash "$record" "$out/ctest" "$ctest" --test-dir "$build" \
    --tests-from-file "$selection" --parallel "$workers" --output-on-failure \
    --output-junit "$out/junit.xml" || status=$?
"$python" -B "$root/count-ctest.py" "$selection" "$out/junit.xml" "$out/execution.json"
tail -12 "$out/ctest.stdout"
if [[ "$mode" == release && "$status" -eq 0 ]]; then
    nl_inputs="$source/tests/p605"
    cp -p "$source/tests/p605/mixed-frozen.json" "$out/"
    bash "$record" "$out/p605-named-output" "$python" -B "$root/named-output.py" \
        "$build/newlangc" "$nl_inputs"
fi
exit "$status"
