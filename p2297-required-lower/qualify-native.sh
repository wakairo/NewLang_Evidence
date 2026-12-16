#!/usr/bin/env bash
set -euo pipefail
out=/workspace/scratch/p2297-required-lower
toolchain=(/workspace/p1544-6afecbd5/repo/.deps/toolchains/*/*/bin)
export PATH="/workspace/newlang-tools/bin:${toolchain[0]}:$PATH"
test "$(git rev-parse HEAD^{tree})" = 32780867bc660c5b1fed146f55d7351cb23f7d77
test "$(cat "$out/final-build.status")" = 0
sha256sum -c "$out/final-compiler-artifacts.sha256.txt" > "$out/native-compiler-verification.txt"
python3 -B "$out/measure-cli.py" fixed-final ../build/newlangc > "$out/fixed-final.tsv"
python3 -B "$out/inventory-delta.py" /workspace/scratch/p2297-slot-repair/final-ctest-inventory.json \
    "$out/final-ctest-inventory.json" > "$out/inventory-delta.txt"
for host in gcc clang; do
    date -u +%FT%TZ > "$out/final-native-$host-start.txt"
    status=0
    python3 -B tests/p2297/run.py ../build/newlangc ../build/p2227_observe ../build/p2297_fragment \
        "$(command -v "$host")" none "$out/final-native-$host" > "$out/final-native-$host.log" 2>&1 || status=$?
    printf '%s\n' "$status" > "$out/final-native-$host.status"
    test "$status" -eq 0
done
diff -u "$out/final-native-gcc.log" "$out/final-native-clang.log" > "$out/hosts-results.diff"
cat "$out/inventory-delta.txt"
tail -7 "$out/final-native-clang.log"
