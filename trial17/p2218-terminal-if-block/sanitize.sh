set -eu -o pipefail
cd "$(dirname "$0")"
export ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1
regex='^(p2218_|p2143_if_field|p718_if_return|p694_named_output|p2095_|p2103_|p2106_|p2208_|p2212_|p2204_|p2140_quantity_if_rollback)'
for name in address undefined; do
  CC=clang cmake -S source -B "$name" -DNEWLANG_FRONTEND_ONLY=ON -DCMAKE_BUILD_TYPE=Debug -DNEWLANG_SANITIZER="$name" > "final/$name-configure.log" 2>&1
  cmake --build "$name" -j2 --target newlangc newlangc_p534 p718_public_probe p718_gate_test p2119_owned p733_driver_test p694_fault_test p2204_result_probe p2208_writer_result_probe p2212_writer_helper_probe >"final/$name-build.log" 2>&1
  ctest --test-dir "$name" --show-only=json-v1 -R "$regex" >"final/$name-selected.json"
  ctest --test-dir "$name" --output-on-failure -j2 -R "$regex" --output-junit "$PWD/final/$name.xml" >"final/$name.log" 2>&1
  tail -n5 "final/$name.log"
  python3 measure.py "$name" "final/$name-gate" > "final/$name-measure.log" 2>&1
  df -h .
done
