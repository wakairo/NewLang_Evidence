#!/usr/bin/env bash
set -euo pipefail
root=$PWD
pin=$1
base=726e91348fde775694194b318a9013dd70071ec6
repo=$(realpath ../repo)
record=$(realpath ../p2134-next-caller/run-recorded.sh)
sdk=$(realpath ../repo/.deps/toolchains/debian-13-x86_64-7c9921be7919a10d/newlang-llvm-23.1.3-linux-x64/bin)
cmake=/workspace/newlang-tools/bin/cmake
ctest=/workspace/newlang-tools/bin/ctest
python=/workspace/newlang-tools/bin/python3
out="$root/raw/full"
mkdir -p "$out"
scratch=$(mktemp -d /dev/shm/p2163-qualification.XXXXXX)
source="$scratch/source"
build="$scratch/build"
cleanup() {
    if [[ -f "$source/.git" ]]; then
        if [[ -f "$scratch/original.h" ]]; then
            cp -p "$scratch/original.h" "$source/src/semantic_internal.h"
        fi
        git -C "$repo" worktree remove "$source"
    fi
    rm -rf -- "$scratch"
}
trap cleanup EXIT
export PATH="$sdk:$PATH" TMPDIR="$scratch/tmp"
mkdir -p "$TMPDIR" "$build/.cmake/api/v1/query"
touch "$build/.cmake/api/v1/query/codemodel-v2"
bash "$record" "$out/worktree" git -C "$repo" worktree add --detach "$source" "$base"

snapshot() {
    local side=$1
    local folder="$out/$side"
    mkdir "$folder" "$folder/codemodel"
    bash "$record" "$folder/pin" git -C "$source" show -s --format='%H%n%T%n%P'
    bash "$record" "$folder/configure" "$cmake" -S "$source" -B "$build" \
        -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=ON -DCMAKE_BUILD_TYPE=Release \
        -DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
        -DCMAKE_C_COMPILER=/usr/bin/gcc "-DPython3_EXECUTABLE=$python" \
        "-DCMAKE_PROJECT_INCLUDE=$source/cmake/independent-r-tests-hook.cmake"
    bash "$record" "$folder/build" "$cmake" --build "$build" --parallel 4
    bash "$record" "$folder/inventory" "$ctest" --test-dir "$build" --show-only=json-v1
    cp "$build"/.cmake/api/v1/reply/codemodel-v2-*.json \
       "$build"/.cmake/api/v1/reply/target-*.json "$folder/codemodel/"
    cp "$build/compile_commands.json" "$folder/"
    bash "$record" "$folder/compiler-sha" sha256sum "$build/newlangc" "$build/p605_public_probe"
    for name in p634_historical_hash.unit p605_arithmetic_comparison.integration p605_mutant_phase.unit; do
        bash "$record" "$folder/$name" strace -f -qq -e trace=openat,execve \
            -o "$folder/$name.files" "$ctest" --test-dir "$build" \
            --tests-from-file <(printf '%s\n' "$name") -V --output-on-failure
    done
}

snapshot before
bash "$record" "$out/switch" git -C "$source" switch --detach "$pin"
snapshot after
cmp "$out/before/compile_commands.json" "$out/after/compile_commands.json"
cmp "$out/before/compiler-sha.stdout" "$out/after/compiler-sha.stdout"
bash "$record" "$out/impact" "$python" -B "$root/impact.py" "$source" "$build" "$base" "$pin" "$out"

header="$source/src/semantic_internal.h"
cp -p "$header" "$scratch/original.h"
printf '\n/* P2163 isolated test: unrelated private header comment. */\n' >> "$header"
git -C "$source" diff --full-index -- src/semantic_internal.h > "$out/unrelated-header.diff"
cmp "$root/raw/baseline/unrelated-header.diff" "$out/unrelated-header.diff"
bash "$record" "$out/ctest-with-header-comment" "$ctest" --test-dir "$build" \
    -R '^(p605_arithmetic_comparison[.]integration|p634_historical_hash[.]unit)$' \
    -V --output-on-failure
cp -p "$scratch/original.h" "$header"
rm "$scratch/original.h"
test -z "$(git -C "$source" status --porcelain)"
bash "$record" "$out/format" bash "$source/scripts/check-format.sh"

bash "$record" "$out/p1098-evidence" "$python" -B "$source/tests/p1098/evidence_test.py"
bash "$record" "$out/p1107-evidence" "$python" -B "$source/tests/p1107/p1098_forward.py"

status=0
bash "$record" "$out/ctest" "$ctest" --test-dir "$build" \
    --tests-from-file "$out/selected.txt" --parallel 4 --output-on-failure \
    --output-junit "$out/junit.xml" || status=$?
"$python" -B "$root/count-ctest.py" "$out/selected.txt" "$out/junit.xml" "$out/execution.json"
tail -15 "$out/ctest.stdout"
exit "$status"
