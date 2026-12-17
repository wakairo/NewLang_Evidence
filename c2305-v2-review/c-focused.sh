set -eu
src="$1"
expected=9d48de463a7220e63347696bc581576e067d7063
test "$(git -C "$src" rev-parse HEAD)" = "$expected"
gcc --version | head -n1
cmake -S "$src" -B "$NEWLANG_BUILD_DIR" -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=ON -DCMAKE_BUILD_TYPE=Debug
cmake --build "$NEWLANG_BUILD_DIR" --parallel 4 --target newlangc p2227_observe p694_fault_test
ctest --test-dir "$NEWLANG_BUILD_DIR" --no-tests=error -R '^p2304_(contracts\.integration|assume_named_output\.unit)$' --output-on-failure
