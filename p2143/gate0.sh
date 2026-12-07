#!/usr/bin/env bash
set -euo pipefail
work=$PWD
repo=$(realpath ../repo)
record=$(realpath ../p2134-next-caller/run-recorded.sh)
base=27ef916c4ad8dc43c599c83557b0750750898184
logs="$work/raw/gate0"
cmake=/workspace/newlang-tools/bin/cmake
mkdir "$logs"
tmp=$(mktemp -d /dev/shm/p2143-gate0.XXXXXX)
cleanup() {
    if [[ -f "$tmp/source/.git" ]]; then
        git -C "$repo" worktree remove "$tmp/source"
    fi
    rm -rf -- "$tmp"
}
trap cleanup EXIT
bash "$record" "$logs/worktree" git -C "$repo" worktree add --detach "$tmp/source" "$base"
bash "$record" "$logs/pin" git -C "$tmp/source" show -s --format='%H%n%T%n%P'
bash "$record" "$logs/configure" "$cmake" -S "$tmp/source" -B "$tmp/build" -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=ON -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=/usr/bin/gcc -DPython3_EXECUTABLE=/workspace/newlang-tools/bin/python3
bash "$record" "$logs/build" "$cmake" --build "$tmp/build" --parallel 4 --target newlangc p718_public_probe p718_gate_test p713_public_probe
compiler="$tmp/build/newlangc"
sha256sum "$compiler" > "$logs/compiler.sha256"
paths=(
    first/byte-actual.nl first/entry-byte.nl first/mismatched-arm.nl
    "$tmp/source/tests/p1890/source/roundtrip-in-range.nl"
    "$tmp/source/tests/p713/both_true.nl"
    "$tmp/source/tests/p718/return_false.nl"
    "$tmp/source/tests/p718/continue_false.nl"
    "$tmp/source/tests/p2140/inline.nl"
    "$tmp/source/tests/p2140/terminating-arm.nl"
)
for file in "${paths[@]}"; do
    prefix="$logs/$(basename "$file" .nl)"
    sha256sum "$file" > "$prefix.source.sha256"
    bash "$record" "$prefix.check" "$compiler" --check "$file" || true
    bash "$record" "$prefix.emit" "$compiler" "$file" || true
    printf 'KEEP\n' > "$prefix.saved.c"
    bash "$record" "$prefix.named" "$compiler" --emit-c17-to "$prefix.saved.c" "$file" || true
    if [[ $(cat "$prefix.emit.status") == 0 ]]; then
        cmp "$prefix.emit.stdout" "$prefix.saved.c"
        cp "$prefix.emit.stdout" "$tmp/value.c"
        bash "$record" "$prefix.strict" gcc -std=c17 -Wall -Wextra -Wpedantic -Werror -O2 "$tmp/value.c" -o "$tmp/value"
        bash "$record" "$prefix.native" "$tmp/value"
    else
        test ! -s "$prefix.emit.stdout"
        printf 'KEEP\n' | cmp - "$prefix.saved.c"
    fi
    printf '%s CHECK=%s C17=%s C-bytes=%s named=%s\n' "$(basename "$file")" "$(cat "$prefix.check.status")" "$(cat "$prefix.emit.status")" "$(wc -c < "$prefix.emit.stdout")" "$(cat "$prefix.named.status")"
done
for source in return_false continue_false; do
    bash "$record" "$logs/$source.owned" "$tmp/build/p718_public_probe" "$tmp/source/tests/p718/$source.nl"
done
bash "$record" "$logs/both_true.owned" "$tmp/build/p713_public_probe" "$tmp/source/tests/p713/both_true.nl"
