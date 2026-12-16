set -eu
inputs=$1
repo=$NEWLANG_RUN_DIR/source
build=$NEWLANG_BUILD_DIR
out=$NEWLANG_OUTPUT_DIR
git init -q "$repo"
git -C "$repo" fetch --quiet --depth=1 --no-tags https://github.com/wakairo/NewLang_Compiler.git "$2"
git -C "$repo" -c advice.detachedHead=false checkout --quiet --detach FETCH_HEAD
test "$(git -C "$repo" rev-parse HEAD)" = "$2"
test "$(git -C "$repo" rev-parse 'HEAD^{tree}')" = "$3"
printf 'PIN=%s\nTREE=%s\n' "$2" "$3"
cmake -S "$repo" -B "$build" -G 'Unix Makefiles' -DCMAKE_BUILD_TYPE=Release -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_C_COMPILER=/usr/bin/cc
cmake --build "$build" --parallel 2 --target newlangc
python3 "$inputs/compare.py" "$build/newlangc" "$inputs" "$out" "$build" >"$out/receipt.tsv"
cat "$out/receipt.tsv"
