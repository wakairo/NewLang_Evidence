#!/usr/bin/env bash
set -euo pipefail
work=/workspace/scratch/p2307
source_dir="$work/source"
build="$work/build"
raw="$work/raw"
mode="${1:?address or undefined}"
case "$mode" in
    address|undefined) ;;
    *) exit 2 ;;
esac
toolchain=(/workspace/p1544-6afecbd5/repo/.deps/toolchains/*/*/bin)
export PATH="/workspace/newlang-tools/bin:${toolchain[0]}:$PATH"
export TMPDIR="$work/temp"
export ASAN_OPTIONS=detect_leaks=1:halt_on_error=1
export UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1
expected=20678278ba8b0bb6fe764cdfc111d341d5b2d845
test "$(git -C "$source_dir" rev-parse HEAD)" = "$expected"
test -z "$(git -C "$source_dir" status --porcelain=v1)"
git -C "$source_dir" rev-parse HEAD HEAD^{tree} > "$raw/$mode-pin.txt"
"${toolchain[0]}/clang" --version >> "$raw/$mode-pin.txt"
cmake_args=(-S "$source_dir" -B "$build" -DNEWLANG_FRONTEND_ONLY=ON
    -DBUILD_TESTING=ON -DCMAKE_BUILD_TYPE=RelWithDebInfo
    "-DCMAKE_C_COMPILER=${toolchain[0]}/clang"
    -DCMAKE_C_FLAGS=-fno-pie -DCMAKE_EXE_LINKER_FLAGS=-no-pie
    "-DNEWLANG_SANITIZER=$mode")
if [ "$mode" = address ]; then
    saved="$raw/normal-final-capsule"
    mkdir "$saved"
    for name in p1208-oom p1253-source-native p1253-oom p1117-native p1117-c217-native; do
        if [ -d "$build/$name" ]; then
            tar -czf "$saved/$name.tar.gz" -C "$build" "$name"
            tar -tzf "$saved/$name.tar.gz" > "$saved/$name.members"
            rm -rf -- "$build/$name"
        fi
    done
    cmake_args=(--fresh "${cmake_args[@]}")
fi
printf '%q ' cmake "${cmake_args[@]}" > "$raw/$mode-command.txt"
printf '\n' >> "$raw/$mode-command.txt"
cmake "${cmake_args[@]}" > "$raw/$mode-configure.log" 2>&1
targets=(newlangc p2227_observe p2119_owned p694_fault_test local_root_test
    p733_driver_test p2208_writer_result_probe p2212_writer_helper_probe
    p605_public_probe p634_ended_root_gate p1123_oom p1208_oom)
cmake --build "$build" -j 4 --target "${targets[@]}" > "$raw/$mode-build.log" 2>&1
for target in "${targets[@]}"; do
    sha256sum "$build/$target"
done >> "$raw/$mode-pin.txt"
rule='^(p2307_|p2304_|p2227_|p1123_11-prefix-current_oom|p1208_oom|local_root_(direct_write_root|conflict|negatives|checked_c)|p2212_writer_helper_native|p2208_writer_result_native|p1882_|p2290_integer_conversions|p605_|p634_|cli\.)'
ctest --test-dir "$build" --show-only=json-v1 -R "$rule" > "$raw/$mode-inventory.json"
python3 -B - "$raw/$mode-inventory.json" <<'PY'
import json,sys
with open(sys.argv[1]) as stream:
    tests=json.load(stream)['tests']
assert all('command' in test for test in tests), [test['name'] for test in tests if 'command' not in test]
print(len(tests),'configured tests')
PY
status=0
ctest --test-dir "$build" --output-on-failure -j 1 -R "$rule" > "$raw/$mode-ctest.log" 2>&1 || status=$?
printf '%s\n' "$status" > "$raw/$mode-ctest.status"
cp "$build/Testing/Temporary/LastTest.log" "$raw/$mode-ctest-details.log"
if [ -d "$build/p1208-oom" ]; then
    mv "$build/p1208-oom" "$raw/$mode-p1208-oom"
fi
tail -27 "$raw/$mode-ctest.log"
exit "$status"
