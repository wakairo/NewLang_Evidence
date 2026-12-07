set -euo pipefail
root=$PWD
record=$(realpath ../p2134-next-caller/run-recorded.sh)
repo=$(realpath ../repo)
base=726e91348fde775694194b318a9013dd70071ec6
log="$root/raw/baseline"
mkdir "$log"
scratch=$(mktemp -d /dev/shm/p2163-baseline.XXXXXX)
cleanup() {
    if [[ -f "$scratch/source/.git" ]]; then
        if [[ -f "$scratch/original.h" ]]; then
            cp -p "$scratch/original.h" "$scratch/source/src/semantic_internal.h"
        fi
        git -C "$repo" worktree remove "$scratch/source"
    fi
    rm -rf -- "$scratch"
}
trap cleanup EXIT
export TMPDIR="$scratch"
cmake=/workspace/newlang-tools/bin/cmake
ctest=/workspace/newlang-tools/bin/ctest
bash "$record" "$log/worktree" git -C "$repo" worktree add --detach "$scratch/source" "$base"
bash "$record" "$log/configure" "$cmake" -S "$scratch/source" -B "$scratch/build" \
   -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=ON -DCMAKE_BUILD_TYPE=Release \
   -DCMAKE_C_COMPILER=/usr/bin/gcc -DPython3_EXECUTABLE=/workspace/newlang-tools/bin/python3
bash "$record" "$log/build" "$cmake" --build "$scratch/build" --parallel 4 \
   --target newlangc p605_public_probe
bash "$record" "$log/compiler-sha" sha256sum "$scratch/build/newlangc" "$scratch/build/p605_public_probe"
bash "$record" "$log/ctest-before" "$ctest" --test-dir "$scratch/build" \
   -R '^(p605_|p634_historical_hash)' -V --output-on-failure
header="$scratch/source/src/semantic_internal.h"
cp -p "$header" "$scratch/original.h"
printf '\n/* P2163 isolated test: unrelated private header comment. */\n' >> "$header"
git -C "$scratch/source" diff --full-index -- src/semantic_internal.h > "$log/unrelated-header.diff"
status=0
bash "$record" "$log/ctest-with-header-comment" "$ctest" --test-dir "$scratch/build" \
   -R '^(p605_arithmetic_comparison[.]integration|p634_historical_hash[.]unit)$' \
   -V --output-on-failure || status=$?
test "$status" -eq 8
cp -p "$scratch/original.h" "$header"
test -z "$(git -C "$scratch/source" status --porcelain)"
tail -12 "$log/ctest-before.stdout"
tail -12 "$log/ctest-with-header-comment.stdout"
