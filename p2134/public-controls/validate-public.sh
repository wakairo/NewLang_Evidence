#!/usr/bin/env bash
set -euo pipefail
mode=$1
pin=${2:-$(git -C source rev-parse HEAD)}
source_repo="$PWD/source"
record="$PWD/run-recorded.sh"
cmake=$(realpath ../p1863-repair-af098e9f/tools/cmake/data/bin/cmake)
ctest="$(dirname "$cmake")/ctest"
toolchain=$(realpath ../repo/.deps/toolchains/debian-13-x86_64-7c9921be7919a10d/newlang-llvm-23.1.3-linux-x64/bin)
scratch=$(mktemp -d "/dev/shm/p2134-$mode.XXXXXX")
cleanup() {
    if [[ -f "$scratch/source/.git" ]]; then
        git -C "$source_repo" worktree remove "$scratch/source"
    fi
    rm -rf -- "$scratch"
}
trap cleanup EXIT
ev="$PWD/raw/$mode-${pin:0:8}"
mkdir -- "$ev" "$scratch/temp"
export TMPDIR="$scratch/temp"
case "$mode" in
  gcc|combined) host=/usr/bin/gcc; sanitizer=none; type=Release; build_jobs=4; test_jobs=3 ;;
  asan) host="$toolchain/clang"; sanitizer=address; type=Debug; build_jobs=2; test_jobs=2
    export ASAN_OPTIONS=detect_leaks=1:halt_on_error=1
    ;;
  ubsan) host="$toolchain/clang"; sanitizer=undefined; type=Debug; build_jobs=2; test_jobs=2
    export UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1
    ;;
  *) exit 2 ;;
esac
bash "$record" "$ev/temp-worktree" git -C "$source_repo" worktree add --detach --no-checkout "$scratch/source" "$pin"
bash "$record" "$ev/temp-paths" git -C "$scratch/source" sparse-checkout set --no-cone '/CMakeLists.txt' '/.clang-format' '/cmake/' '/include/' '/src/' '/tests/' '/scripts/' '/.github/'
bash "$record" "$ev/temp-pin" git -C "$scratch/source" checkout --detach "$pin"
git -C "$scratch/source" diff --exit-code
bash "$record" "$ev/pin" git -C "$scratch/source" show -s --format='%H%n%T%n%P'
bash "$record" "$ev/host" "$host" --version
bash "$record" "$ev/configure" "$cmake" -S "$scratch/source" -B "$scratch/build" -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=ON "-DCMAKE_BUILD_TYPE=$type" "-DCMAKE_C_COMPILER=$host" "-DNEWLANG_SANITIZER=$sanitizer"
targets=(newlangc newlangc_p534 p534_public_probe p534_semantic_gate p534_fault_test p541_public_probe p541_fault_test p791_one_probe p791_two_probe p791_parser_oom p791_issuer_oom p694_fault_test p2045_read_probe p2050_read_probe p2058_update_probe p605_public_probe p2127_probe p2127_registration p2119_owned)
bash "$record" "$ev/build" "$cmake" --build "$scratch/build" --parallel "$build_jobs" --target "${targets[@]}"
bash "$record" "$ev/compiler-digest" sha256sum "$scratch/build/newlangc"
tests='^p(534_|541_|791_|2045_|2050_|2058_|2127_|634_historical|605_arithmetic)'
bash "$record" "$ev/inventory" "$ctest" --test-dir "$scratch/build" -R "$tests" -N
if [[ "$mode" == gcc || "$mode" == combined ]]; then
    bash "$record" "$ev/frozen-first" python3 "$PWD/measure-first.py" "$scratch/build/newlangc" "$scratch/source/tests/p2058/run.py" "$ev" "$toolchain/clang" "$scratch/temp" candidate
    bash "$record" "$ev/interleaved-discard" python3 "$PWD/public-79ead9e7/measure-boundary.py" "$scratch/build/newlangc" "$scratch/temp" "$ev"
fi
status=0
bash "$record" "$ev/ctest" "$ctest" --test-dir "$scratch/build" -R "$tests" --parallel "$test_jobs" --output-on-failure -V --output-junit "$ev/ctest.junit.xml" || status=$?
tail -14 "$ev/ctest.stdout"
(cd "$ev" && sha256sum -- *) > "$ev.sha256"
exit "$status"
