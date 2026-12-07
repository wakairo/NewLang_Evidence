#!/usr/bin/env bash
set -euo pipefail
mode=$1
pin=$2
repo=$(realpath ../repo)
record=$(realpath ../p2134-next-caller/run-recorded.sh)
cmake=/workspace/newlang-tools/bin/cmake
ctest=/workspace/newlang-tools/bin/ctest
python=/workspace/newlang-tools/bin/python3
sdk=$(realpath ../repo/.deps/toolchains/debian-13-x86_64-7c9921be7919a10d/newlang-llvm-23.1.3-linux-x64/bin)
logs="$PWD/repair/raw/$mode-${pin:0:8}-final"
mkdir "$logs"
scratch=$(mktemp -d "/dev/shm/p2150-repair-$mode.XXXXXX")
cleanup() {
    if [[ -f "$scratch/source/.git" ]]; then
        git -C "$repo" worktree remove "$scratch/source"
    fi
    rm -rf -- "$scratch"
}
trap cleanup EXIT
mkdir "$scratch/tmp"
export TMPDIR="$scratch/tmp"
export PATH="$sdk:$PATH"
case "$mode" in
    release) host=/usr/bin/gcc; sanitizer=none; config=Release ;;
    asan) host="$sdk/clang"; sanitizer=address; config=Debug
        export ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 ;;
    ubsan) host="$sdk/clang"; sanitizer=undefined; config=Debug
        export UBSAN_OPTIONS=print_stacktrace=1:halt_on_error=1 ;;
    *) exit 2 ;;
esac
targets=(newlangc p2150_owned p2146_owned p2119_owned p2127_probe
    p2127_registration p974_driver p718_public_probe p718_gate_test p1117_probe
    p1208_roles p1193_roles p1304_cli_oom p605_public_probe p634_ended_root_gate)
selection='^(p2150_|p2146_|p2143_|p2140_|p2137_|p2119_|p2127_|p1304_(native|named_failure|prior_C17)|p1117_native|p1208_(native|negative)[.]|p605_|p634_|p2032_registered_writer_octet[.])'
bash "$record" "$logs/worktree" git -C "$repo" worktree add --detach "$scratch/source" "$pin"
bash "$record" "$logs/pin" git -C "$scratch/source" show -s --format='%H%n%T%n%P%n%cI'
bash "$record" "$logs/configure" "$cmake" -S "$scratch/source" -B "$scratch/build" \
    -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=ON "-DCMAKE_BUILD_TYPE=$config" \
    "-DCMAKE_C_COMPILER=$host" "-DNEWLANG_SANITIZER=$sanitizer" "-DPython3_EXECUTABLE=$python"
bash "$record" "$logs/build" "$cmake" --build "$scratch/build" -j2 --target "${targets[@]}"
bash "$record" "$logs/compiler" sha256sum "$scratch/build/newlangc"
status=0
bash "$record" "$logs/ctest" "$ctest" --test-dir "$scratch/build" -R "$selection" \
    --parallel 2 -V --output-junit "$logs/junit.xml" || status=$?
tail -18 "$logs/ctest.stdout"
if [[ $status == 0 ]]; then
    bash "$record" "$logs/mixed-rollback" "$scratch/build/p2119_owned" rollback \
        "$scratch/source/tests/p2150/source/bool-order.nl"
fi
if [[ "$mode" == release && $status == 0 ]]; then
    bash repair/measure.sh "$scratch/build/newlangc" "$scratch/build/p2150_owned" "$logs/cli"
    test "$(cat "$logs/cli/scalar-predicate.check.status")" = 0
    test "$(cat "$logs/cli/scalar-predicate.emit.status")" = 4
    cmp "$logs/cli/c-u8-control.emit.stdout" repair/raw/original-mixed/c-u8-control.emit.stdout
    for name in project receive positional constructor nested unit ordered scalar-control; do
        bash "$record" "$logs/$name.emit" "$scratch/build/newlangc" "$scratch/source/tests/p2150/source/$name.nl"
        cmp "$logs/$name.emit.stdout" "raw/release-23da2985-complete/$name.emit.stdout"
    done
    for name in bool-actual bool-order; do
        "$python" -B - "$scratch/source/tests/p2150/run.py" "$name" "$logs/cli/$name.emit.stdout" \
            "$logs/$name.observed.c" "$logs/$name.expected" <<'PY_OBSERVE'
from pathlib import Path
import runpy
import sys

runner, name, source, observed, expected = sys.argv[1:]
tests = runpy.run_path(runner)
Path(observed).write_bytes(tests["annotated"](Path(source).read_bytes(), (b"uint8_t", b"size_t", b"_Bool")))
Path(expected).write_text(tests["CASES"][name][1])
PY_OBSERVE
        for cc in "$host" "$sdk/clang"; do
            for opt in 0 2; do
                prefix="$logs/$name-${cc##*/}-O$opt"
                bash "$record" "$prefix.compile" "$cc" -std=c17 -Wall -Wextra -Werror \
                    -pedantic-errors "-O$opt" "$logs/$name.observed.c" -o "$scratch/observed"
                bash "$record" "$prefix.native" "$scratch/observed"
                cmp "$prefix.native.stdout" "$logs/$name.expected"
            done
        done
    done
    inputs="$scratch/source/tests/p2150/source"
    bash "$record" "$logs/named-oom" "$python" -B "$PWD/named-oom.py" \
        "$scratch/build/newlangc" "$scratch/build/p1304_cli_oom" "$inputs/bool-order.nl" "$logs/host-oom"
    preserve="$scratch/unchanged.c"
    printf 'Keep this file unchanged\n' > "$preserve"
    cp -p "$preserve" "$scratch/sentinel"
    bash "$record" "$logs/local-update.check" "$scratch/build/newlangc" --check "$inputs/local-update.nl"
    result=0
    bash "$record" "$logs/local-update.emit" "$scratch/build/newlangc" "$inputs/local-update.nl" || result=$?
    test "$result" == 4
    test ! -s "$logs/local-update.emit.stdout"
    result=0
    bash "$record" "$logs/local-update.named" "$scratch/build/newlangc" --emit-c17-to "$preserve" "$inputs/local-update.nl" || result=$?
    test "$result" == 4
    test ! -s "$logs/local-update.named.stdout"
    cmp "$preserve" "$scratch/sentinel"
fi
exit "$status"
