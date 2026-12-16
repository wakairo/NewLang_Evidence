#!/bin/sh
set -eu
label=$1
commit=$2
tree=$3
expect=$4
inputs=$5
repo=$NEWLANG_RUN_DIR/source
out=$NEWLANG_OUTPUT_DIR
build=$NEWLANG_BUILD_DIR
printf 'pin=%s\n' "$label"
git init -q "$repo"
git -C "$repo" -c http.version=HTTP/1.1 fetch --quiet --depth=1 --no-tags https://github.com/wakairo/NewLang_Compiler.git "$commit"
git -C "$repo" -c advice.detachedHead=false checkout --quiet --detach FETCH_HEAD
actual_commit=$(git -C "$repo" rev-parse HEAD)
actual_tree=$(git -C "$repo" rev-parse 'HEAD^{tree}')
printf 'commit=%s\ntree=%s\n' "$actual_commit" "$actual_tree"
test "$actual_commit" = "$commit"
test "$actual_tree" = "$tree"
cmake -S "$repo" -B "$build" -G 'Unix Makefiles' \
  -DCMAKE_BUILD_TYPE=Release -DNEWLANG_FRONTEND_ONLY=ON \
  -DNEWLANG_SANITIZER=none -DPython3_EXECUTABLE=/usr/bin/python3 -DCMAKE_C_COMPILER=/usr/bin/cc
cmake --build "$build" --parallel 2 --target p497_literal_test p603_comparison_test source_slice_test
cc -std=c17 -Wall -Wextra -Wpedantic -Werror -O2 -I"$repo/include" -I"$repo/tests/support" \
  "$inputs/probe.c" "$build/libnewlang_semantic.a" "$build/libnewlang_checked.a" \
  "$build/libnewlang_parser.a" "$build/libnewlang_syntax.a" "$build/libnewlang_lexer.a" \
  "$build/libnewlang_source.a" "$build/libnewlang_diagnostic.a" -o "$build/fragment-probe"
status=0
"$build/fragment-probe" "$inputs/source-fragment.pank" "$expect" \
  >"$out/probe.stdout" 2>"$out/probe.stderr" || status=$?
printf '%s\n' "$status" >"$out/probe.status"
cat "$out/probe.stdout" "$out/probe.stderr"
test "$status" -eq 0
ctest --test-dir "$build" -j2 --timeout 60 --no-tests=error --output-on-failure \
  -R '^(p497_usize_(parser|values|body|failures)|p603_comparison_(parser|values|rollback|oom)|p5_(parser|binding|receiving|aggregate|failure|diagnostic|integer_conversion))[.]unit$'
