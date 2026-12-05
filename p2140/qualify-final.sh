#!/usr/bin/env bash
set -euo pipefail
ulimit -c 0
mode=$1
pin=$2
repo=$(realpath ../repo)
record=$(realpath ../p2134-next-caller/run-recorded.sh)
cmake=$(realpath ../p1863-repair-af098e9f/tools/cmake/data/bin/cmake)
ctest="${cmake%/*}/ctest"
sdk=$(realpath ../repo/.deps/toolchains/debian-13-x86_64-7c9921be7919a10d/newlang-llvm-23.1.3-linux-x64/bin)
export PATH="$sdk:$PATH"
logs="$PWD/raw/$mode-${pin:0:8}"
mkdir "$logs"
scratch=$(mktemp -d "/dev/shm/p2140-$mode.XXXXXX")
cleanup() {
    if [[ -f "$scratch/source/.git" ]]; then
        git -C "$repo" worktree remove "$scratch/source"
    fi
    rm -rf -- "$scratch"
}
trap cleanup EXIT
mkdir "$scratch/tmp"
export TMPDIR="$scratch/tmp"
export P2137_RAW="$logs/guest"
case "$mode" in
  gcc|gcc-related) host=/usr/bin/gcc; sanitizer=none; configuration=Release; jobs=5 ;;
  asan|asan-p1623) host="$sdk/clang"; sanitizer=address; configuration=Debug; jobs=4
        export ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 ;;
  ubsan|ubsan-p1623) host="$sdk/clang"; sanitizer=undefined; configuration=Debug; jobs=4
         export UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1 ;;
  *) exit 2 ;;
esac
bash "$record" "$logs/storage-before" df -h "$scratch" "$logs"
bash "$record" "$logs/inodes-before" df -i "$scratch" "$logs"
bash "$record" "$logs/worktree" git -C "$repo" worktree add --detach "$scratch/source" "$pin"
bash "$record" "$logs/pin" git -C "$scratch/source" show -s --format='%H%n%T%n%P'
bash "$record" "$logs/host" "$host" --version
bash "$record" "$logs/configure" "$cmake" -S "$scratch/source" -B "$scratch/build" \
    -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=ON "-DCMAKE_BUILD_TYPE=$configuration" \
    "-DCMAKE_C_COMPILER=$host" "-DNEWLANG_SANITIZER=$sanitizer"

if [[ "$mode" == gcc ]]; then
    bash "$record" "$logs/build" "$cmake" --build "$scratch/build" --parallel "$jobs"
    selection=()
elif [[ "$mode" == *-p1623 ]]; then
    bash "$record" "$logs/build" "$cmake" --build "$scratch/build" --parallel "$jobs" \
        --target newlangc p1623_probe
    selection=(-R '^p1623_')
else
    targets=(newlangc p2119_owned p974_driver p718_public_probe
             p1117_probe p1208_roles p1193_roles newlangc_p534
             u8_call_checked_probe p521_owned_probe p534_public_probe
             p541_public_probe node_join_proof_test five_checked_probe
             nested_u8_checked_probe p1615_probe p1623_probe p1654_probe p1673_probe)
    bash "$record" "$logs/build" "$cmake" --build "$scratch/build" --parallel "$jobs" \
        --target "${targets[@]}"
    selection=(-R '^(p2140_|p2137_|p974_named_|p1615_multi_argument_native[.]|p1623_|p1654_|p1658_|p1662_|p1668_|p1677_|p1707_|p1712_|p1900_direct_unit_copy[.]|nested_u8_checked_c[.]|u8_call_checked_c[.]|c17_target_model[.]|p2067_|p2071_|p2073_|p2077_|p2095_|p2099_|p1117_native[.]|p1208_(native|negative)[.])')
fi
if [[ "$sanitizer" == none ]]; then
    # A real narrower target complements the portable C header regressions.
    bash "$record" "$logs/abi-source" "$scratch/build/newlangc" "$scratch/source/tests/p2140/inline.nl"
    cp "$logs/abi-source.stdout" "$scratch/abi.c"
    for opt in 0 2; do
        status=0
        bash "$record" "$logs/abi-i386-O$opt" "$sdk/clang" --target=i386-unknown-linux-gnu \
            -ffreestanding -std=c17 -pedantic-errors -Wall -Wextra -Werror "-O$opt" \
            -c "$scratch/abi.c" -o "$scratch/abi-O$opt.o" || status=$?
        test "$status" == 1
        test ! -e "$scratch/abi-O$opt.o"
        rg -q 'NewLang usize target mismatch' "$logs/abi-i386-O$opt.stderr"
    done
fi
bash "$record" "$logs/compiler" sha256sum "$scratch/build/newlangc"
bash "$record" "$logs/inventory" "$ctest" --test-dir "$scratch/build" --show-only=json-v1
jq -r '.tests[] | select(.name == "p2077_comparison_bool_consumer.integration") |
       .properties[] | select(.name == "TIMEOUT") | .value' \
    "$logs/inventory.stdout" > "$logs/p2077-timeout.txt"
status=0
bash "$record" "$logs/ctest" "$ctest" --test-dir "$scratch/build" "${selection[@]}" \
    --parallel 4 --output-on-failure --output-junit "$logs/junit.xml" || status=$?
bash "$record" "$logs/storage-after" df -h "$scratch" "$logs"
tail -22 "$logs/ctest.stdout"
(cd "$logs" && find . -type f -print0 | sort -z | xargs -0 sha256sum) > "$logs.sha256"
exit "$status"
