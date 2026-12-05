#!/usr/bin/env bash
set -euo pipefail
mode=$1
pin=$2
task_dir=$PWD
repo="$PWD/../../repo"
record="$PWD/../../p2134-next-caller/run-recorded.sh"
tool_bin=$(realpath ../../repo/.deps/toolchains/debian-13-x86_64-7c9921be7919a10d/newlang-llvm-23.1.3-linux-x64/bin)
export PATH="$tool_bin:$PATH"
cmake=$(realpath ../../p1863-repair-af098e9f/tools/cmake/data/bin/cmake)
ctest="${cmake%/*}/ctest"
logs="$PWD/raw/$mode-${pin:0:8}"
mkdir "$logs"
scratch=$(mktemp -d "/dev/shm/p2137-$mode.XXXXXX")
cleanup() {
    if [[ -f "$scratch/source/.git" ]]; then
        git -C "$repo" worktree remove "$scratch/source"
    fi
    rm -rf -- "$scratch"
}
trap cleanup EXIT
mkdir "$scratch/temp"
export TMPDIR="$scratch/temp"
export P2137_RAW="$logs/test-evidence"
case "$mode" in
  normal) host=/usr/bin/gcc; sanitizer=none; cfg=Release; jobs=4 ;;
  asan) host="$tool_bin/clang"; sanitizer=address; cfg=Debug; jobs=4
        export ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 ;;
  ubsan) host="$tool_bin/clang"; sanitizer=undefined; cfg=Debug; jobs=4
         export UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1 ;;
  *) exit 2 ;;
esac
bash "$record" "$logs/worktree" git -C "$repo" worktree add --detach --no-checkout "$scratch/source" "$pin"
bash "$record" "$logs/path-set" git -C "$scratch/source" sparse-checkout set --no-cone '/CMakeLists.txt' '/cmake/' '/include/' '/src/' '/tests/' '/evidence/p419/' '/scripts/' '/.github/' '/.clang-format'
bash "$record" "$logs/checkout" git -C "$scratch/source" checkout --detach "$pin"
bash "$record" "$logs/pin" git -C "$scratch/source" show -s --format='%H%n%T%n%P'
env | awk '/^(ASAN_OPTIONS|UBSAN_OPTIONS)=/' > "$logs/sanitizer-options"
bash "$record" "$logs/host" "$host" --version
bash "$record" "$logs/configure" "$cmake" -S "$scratch/source" -B "$scratch/build" -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=ON "-DCMAKE_BUILD_TYPE=$cfg" "-DCMAKE_C_COMPILER=$host" "-DNEWLANG_SANITIZER=$sanitizer"
tests='^(p974_named_|p1615_multi_argument_native[.]|p1900_direct_unit_copy[.]|nested_u8_checked_c[.]|u8_call_checked_c[.]|c17_target_model[.]|p2137_|cli[.]|p2067_|p2071_|p2073_|p2077_|p2095_|p2099_|p1117_native[.]|p1208_(native|negative)[.]|p2127_nominal|p2058_array4_destination[.])'
targets=(newlangc p2119_owned p718_public_probe p1117_probe p1208_roles
         p1193_roles p2127_probe p2127_registration p2058_update_probe
         p694_fault_test p791_issuer_oom newlangc_p534 u8_call_checked_probe
         p521_owned_probe p534_public_probe p541_public_probe
         node_join_proof_test five_checked_probe p974_driver p1615_probe nested_u8_checked_probe)
if [[ "$mode" != normal ]]; then
    tests='^(p974_named_|p1615_multi_argument_native[.]|p1900_direct_unit_copy[.]|nested_u8_checked_c[.]|u8_call_checked_c[.]|c17_target_model[.]|p2137_|p2067_|p2071_|p2073_|p2077_|p2095_|p2099_|p2058_array4_destination[.])'
fi
bash "$record" "$logs/build" "$cmake" --build "$scratch/build" --parallel "$jobs" --target "${targets[@]}"
bash "$record" "$logs/compiler" sha256sum "$scratch/build/newlangc"
status=0
bash "$record" "$logs/ctest" "$ctest" --test-dir "$scratch/build" -R "$tests" --parallel 2 --output-on-failure -V --output-junit "$logs/junit.xml" || status=$?
if [[ "$mode" == normal && "$status" == 0 ]]; then
    bash "$record" "$logs/first-control" "$scratch/build/newlangc" "$task_dir/../controls/first/unary.nl"
    cmp "$logs/first-control.stdout" "$task_dir/../raw/gate0-correct-c9f16422/unary.nl-c17.stdout"
    P2137_RAW="$logs/strict-clang" bash "$record" "$logs/strict-clang-tests"         python3 -B "$scratch/source/tests/p2137/run.py" "$scratch/build/newlangc" "$tool_bin/clang" none
fi
tail -16 "$logs/ctest.stdout"
(cd "$logs" && find . -type f -print0 | sort -z | xargs -0 sha256sum) > "$logs.sha256"
exit "$status"
