#!/usr/bin/env bash
set -euo pipefail
ulimit -c 0
mode=$1
pin=$2
repo=$(realpath ../repo)
record=$(realpath ../p2134-next-caller/run-recorded.sh)
cmake=/workspace/newlang-tools/bin/cmake
ctest=/workspace/newlang-tools/bin/ctest
sdk=$(realpath ../repo/.deps/toolchains/debian-13-x86_64-7c9921be7919a10d/newlang-llvm-23.1.3-linux-x64/bin)
export PATH="$sdk:$PATH"
logs="$PWD/raw/$mode-${pin:0:8}"
mkdir "$logs"
scratch=$(mktemp -d "/dev/shm/p2143-$mode.XXXXXX")
cleanup() {
    if [[ -f "$scratch/source/.git" ]]; then
        git -C "$repo" worktree remove "$scratch/source"
    fi
    rm -rf -- "$scratch"
}
trap cleanup EXIT
mkdir "$scratch/tmp"
export TMPDIR="$scratch/tmp"
case "$mode" in
    wide|gcc) host=/usr/bin/gcc; sanitizer=none; configuration=Release ;;
    clang) host="$sdk/clang"; sanitizer=none; configuration=Release ;;
    asan) host="$sdk/clang"; sanitizer=address; configuration=Debug
        export ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 ;;
    ubsan) host="$sdk/clang"; sanitizer=undefined; configuration=Debug
        export UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1 ;;
    *) exit 2 ;;
esac
export P2137_RAW="$logs/guest"
bash "$record" "$logs/storage-before" df -h "$scratch" "$logs"
bash "$record" "$logs/inodes-before" df -i "$scratch" "$logs"
bash "$record" "$logs/worktree" git -C "$repo" worktree add --detach "$scratch/source" "$pin"
bash "$record" "$logs/pin" git -C "$scratch/source" show -s --format='%H%n%T%n%P%n%cI'
bash "$record" "$logs/host" "$host" --version
bash "$record" "$logs/configure" "$cmake" -S "$scratch/source" -B "$scratch/build" \
    -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=ON "-DCMAKE_BUILD_TYPE=$configuration" \
    "-DCMAKE_C_COMPILER=$host" "-DNEWLANG_SANITIZER=$sanitizer" \
    -DPython3_EXECUTABLE=/workspace/newlang-tools/bin/python3
if [[ "$mode" == wide ]]; then
    unset P2137_RAW
    bash "$record" "$logs/build" "$cmake" --build "$scratch/build" --parallel 5
    selection=()
else
    targets=(newlangc)
    bash "$record" "$logs/build" "$cmake" --build "$scratch/build" --parallel 4 \
        --target "${targets[@]}"
    selection=(-R '^(p2137_copy_call_native|p2143_if_value)[.]')
fi
bash "$record" "$logs/compiler" sha256sum "$scratch/build/newlangc"
if [[ "$mode" == wide || "$mode" == gcc ]]; then
    bash "$record" "$logs/target-source" "$scratch/build/newlangc" "$scratch/source/tests/p2143/byte-actual.nl"
    cp "$logs/target-source.stdout" "$scratch/other-target.c"
    for opt in 0 2; do
        result=0
        bash "$record" "$logs/i386-O$opt" "$sdk/clang" --target=i386-unknown-linux-gnu \
            -ffreestanding -std=c17 -pedantic-errors -Wall -Wextra -Werror "-O$opt" \
            -c "$scratch/other-target.c" -o "$scratch/i386-O$opt.o" || result=$?
        test "$result" == 1 && test ! -e "$scratch/i386-O$opt.o"
        rg -q 'NewLang usize target mismatch' "$logs/i386-O$opt.stderr"
    done
fi

bash "$record" "$logs/inventory" "$ctest" --test-dir "$scratch/build" --show-only=json-v1
status=0
bash "$record" "$logs/ctest" "$ctest" --test-dir "$scratch/build" "${selection[@]}" \
    --parallel 4 --output-on-failure --output-junit "$logs/junit.xml" || status=$?
bash "$record" "$logs/storage-after" df -h "$scratch" "$logs"
tail -24 "$logs/ctest.stdout"
exit "$status"
