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
logs="$PWD/raw/$mode-${pin:0:8}-complete"
mkdir "$logs"
scratch=$(mktemp -d "/dev/shm/p2146-$mode.XXXXXX")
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
targets=(newlangc p2146_owned p1304_owned p1304_cli_oom p706_public_probe p722_public_probe
    p728_public_probe p718_public_probe p718_gate_test p2119_owned p1117_probe p1208_roles
    p1193_roles)
selection='^(p2146_|p2143_|p706_ref_write_native|p722_callee_return_native|p728_unit_statement_native|p1304_(native|named_failure|prior_C17|owned)|p1745_direct_policy_writer_native|p1975_named_computed_writer|p2032_registered_writer_octet|p2003_post_loan_writer_profiles|p2095_scoped_return_predicate|p2103_scoped_return_prewrite_copy|p1117_native|p1208_(native|negative)[.])'
if [[ "$mode" == release ]]; then
    targets+=(p706_gate_test p722_gate_test p728_gate_test p1304_driver p1295_prefix
        p1295_emit_current p1291_emit_owned p1291_owned p1291_oom p1291_check_oom
        p1280_cli_oom)
    selection="${selection%)}|p1295_|p1055_|p706_proof_handoff_oom|p722_callee_return_proof_oom|p728_unit_statement_(proof|history_oom)|p1304_(consumer_oom|driver_negative)|c17_target_model)"
fi
bash "$record" "$logs/worktree" git -C "$repo" worktree add --detach "$scratch/source" "$pin"
bash "$record" "$logs/pin" git -C "$scratch/source" show -s --format='%H%n%T%n%P%n%cI'
bash "$record" "$logs/configure" "$cmake" -S "$scratch/source" -B "$scratch/build" \
    -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=ON "-DCMAKE_BUILD_TYPE=$config" \
    "-DCMAKE_C_COMPILER=$host" "-DNEWLANG_SANITIZER=$sanitizer" "-DPython3_EXECUTABLE=$python"
bash "$record" "$logs/build" "$cmake" --build "$scratch/build" -j2 --target "${targets[@]}"
bash "$record" "$logs/compiler" sha256sum "$scratch/build/newlangc"
set +e
bash "$record" "$logs/ctest" "$ctest" --test-dir "$scratch/build" -R "$selection" \
    --parallel 2 --output-on-failure --output-junit "$logs/junit.xml"
status=$?
set -e
tail -24 "$logs/ctest.stdout"
if [[ "$mode" == release && $status == 0 ]]; then
    for name in direct-0 direct-1 both-copy-0 both-copy-1; do
        bash "$record" "$logs/$name.emit" "$scratch/build/newlangc" "$PWD/first/$name.nl"
        cp "$logs/$name.emit.stdout" "$scratch/input.c"
        if [[ "$name" == direct-* ]]; then
            cmp "$logs/$name.emit.stdout" "$PWD/raw/gate0/$name.emit.stdout"
        fi
        for cc in "$host" "$sdk/clang"; do
            for opt in 0 2; do
                prefix="$logs/$name-${cc##*/}-O$opt"
                bash "$record" "$prefix.compile" "$cc" -std=c17 -Wall -Wextra -Werror \
                    -pedantic-errors "-O$opt" "$scratch/input.c" -o "$scratch/observed"
                bash "$record" "$prefix.native" "$scratch/observed"
            done
        done
    done
    bash "$record" "$logs/named-oom" "$python" -B "$PWD/named-oom.py" \
        "$scratch/build/newlangc" "$scratch/build/p1304_cli_oom" "$PWD/first/both-copy-0.nl" "$logs/host-oom"
fi
exit "$status"
