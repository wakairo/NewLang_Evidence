set -eu
inputs=$1
repo=$NEWLANG_RUN_DIR/source
build=$NEWLANG_BUILD_DIR
out=$NEWLANG_OUTPUT_DIR
git init -q "$repo"
git -C "$repo" fetch --quiet --depth=1 --no-tags https://github.com/wakairo/NewLang_Compiler.git "$2"
git -C "$repo" -c advice.detachedHead=false checkout -q --detach FETCH_HEAD
test "$(git -C "$repo" rev-parse HEAD)" = "$2"
test "$(git -C "$repo" rev-parse 'HEAD^{tree}')" = "$3"
printf 'COMMIT=%s\nTREE=%s\n' "$2" "$3"
cmake -S "$repo" -B "$build" -G 'Unix Makefiles' -DCMAKE_BUILD_TYPE=Release -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_C_COMPILER=/usr/bin/cc
cmake --build "$build" --parallel 2 --target newlangc
: >"$out/receipt.tsv"
for name in induction local-assertion; do
  source="$inputs/$name.pank"
  status=0
  "$build/newlangc" --check "$source" >"$out/$name.check.stdout" 2>"$out/$name.check.stderr" || status=$?
  printf '%s\tCHECK\t%s\n' "$name" "$status" >>"$out/receipt.tsv"
  status=0
  "$build/newlangc" "$source" >"$out/$name.c" 2>"$out/$name.c.stderr" || status=$?
  printf '%s\tC17\t%s\n' "$name" "$status" >>"$out/receipt.tsv"
  if test "$status" -eq 0; then
    for opt in 0 2; do
      cc -std=c17 -pedantic-errors -Wall -Wextra -Werror -O"$opt" "$out/$name.c" -o "$build/probe-O$opt" >"$out/$name.O$opt.build.stdout" 2>"$out/$name.O$opt.build.stderr"
      ns=0
      "$build/probe-O$opt" >"$out/$name.O$opt.stdout" 2>"$out/$name.O$opt.stderr" || ns=$?
      printf '%s\tNATIVE_O%s\t%s\n' "$name" "$opt" "$ns" >>"$out/receipt.tsv"
    done
  fi
done
cat "$out/receipt.tsv" "$out/induction.check.stderr" "$out/local-assertion.check.stderr" "$out/local-assertion.c.stderr"
