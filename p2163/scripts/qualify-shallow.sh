#!/usr/bin/env bash
set -euo pipefail
root=$PWD
repo=$(realpath ../repo)
record=$(realpath ../p2134-next-caller/run-recorded.sh)
out="$root/raw/shallow-final"
mkdir "$out"
scratch=$(mktemp -d /dev/shm/p2163-shallow.XXXXXX)
trap 'rm -rf -- "$scratch"' EXIT
export TMPDIR="$scratch"
source="$scratch/source"
build="$scratch/build"
cmake=/workspace/newlang-tools/bin/cmake
ctest=/workspace/newlang-tools/bin/ctest
bash "$record" "$out/clone" git -c protocol.file.allow=always clone \
    --depth 1 --no-tags --single-branch --no-local --branch p2163-p605-p634-test-maintenance \
    "file://$repo" "$source"
test "$(git -C "$source" rev-parse HEAD)" = "$1"
test "$(git -C "$source" rev-parse --is-shallow-repository)" = true
test ! -e "$source/.git/objects/info/alternates"
git -C "$source" remote remove origin
test -z "$(git -C "$source" remote)"
{
    git -C "$source" rev-parse HEAD
    git -C "$source" rev-parse --is-shallow-repository
    git -C "$source" rev-list --count HEAD
    printf '%s\n' 'No remotes or alternates'
} > "$out/shallow-identity.txt"
status=0
bash "$record" "$out/historical-commit" git -C "$source" \
    cat-file -e 2cca0c6118cdf725ee68b48e07fc566b29622230 || status=$?
test "$status" -ne 0
bash "$record" "$out/current-header" git -C "$source" rev-parse HEAD:src/semantic_internal.h
bash "$record" "$out/configure" "$cmake" -S "$source" -B "$build" \
    -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=ON -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_C_COMPILER=/usr/bin/gcc -DPython3_EXECUTABLE=/workspace/newlang-tools/bin/python3
bash "$record" "$out/history" "$ctest" --test-dir "$build" \
    -R '^p634_historical_hash[.]unit$' -V --output-on-failure
exported="$scratch/historical-inputs"
mkdir "$exported"
mapfile -t files < <(jq -r '.inputs_from_preimage_commit | keys[]' \
    "$source/tests/p634/history/manifest.json")
git -C "$source" archive --format=tar HEAD tests/p634/history "${files[@]}" |
    tar -xf - -C "$exported"
test ! -e "$exported/.git" && test ! -e "$exported/src"
bash "$record" "$out/history-exported" python3 -B "$exported/tests/p634/history/verify.py"
pack="$source/tests/p634/history/p605.gitpack"
cp -p "$pack" "$scratch/fixture-original"
printf '\0' >> "$pack"
status=0
bash "$record" "$out/altered-pack" "$ctest" --test-dir "$build" \
    -R '^p634_historical_hash[.]unit$' -V --output-on-failure || status=$?
test "$status" -eq 8
rg -q 'AssertionError: P605 historical pack' "$out/altered-pack.stdout"
cp -p "$scratch/fixture-original" "$pack"
test -z "$(git -C "$source" status --porcelain)"
tail -9 "$out/history.stdout"
tail -9 "$out/altered-pack.stdout"
