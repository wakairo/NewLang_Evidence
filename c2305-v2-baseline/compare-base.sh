set -eu
fixed=9af43bdada4a383ad5fa2fbf8f844f91614a3e20
git clone --quiet --no-tags --depth=1 --single-branch --branch main https://github.com/wakairo/NewLang_Compiler.git source
test "$(git -C source rev-parse HEAD)" = "$fixed"
test "$(git -C source rev-parse 'HEAD^{tree}')" = e89853007a9cd25586f6de2e9c5c7cbc0ce91176
cmake -S source -B "$NEWLANG_BUILD_DIR" -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release
cmake --build "$NEWLANG_BUILD_DIR" --target newlangc --parallel 4
cd "$NEWLANG_OUTPUT_DIR"
mkdir first
cp "$1/"*.nl first/
for file in first/*.nl; do
  name="${file##*/}"
  status=0
  timeout 25 "$NEWLANG_BUILD_DIR/newlangc" --check "$file" >"$name-check.out" 2>"$name-check.err" || status=$?
  printf '%s\n' "$status" >"$name-check.status"
  printf '%s CHECK %s\n' "$name" "$status"
  cat "$name-check.err"
  sha256sum "$name-check.out" "$name-check.err"
  if [[ "$status" == 0 ]]; then
    status=0
    timeout 25 "$NEWLANG_BUILD_DIR/newlangc" "$file" >"$name-emit.out" 2>"$name-emit.err" || status=$?
    printf '%s\n' "$status" >"$name-emit.status"
    printf '%s emit %s\n' "$name" "$status"
    cat "$name-emit.err"
    sha256sum "$name-emit.out" "$name-emit.err"
  fi
done
