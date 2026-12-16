#!/usr/bin/env bash
set -euo pipefail
out=/workspace/scratch/p2297-required-lower/final-fault
test "$(git rev-parse HEAD^{tree})" = 32780867bc660c5b1fed146f55d7351cb23f7d77
source_path=tests/p2297/required-lower.pank
status=0
../build/p2119_owned rollback "$source_path" > "$out/rollback.stdout" 2> "$out/rollback.stderr" || status=$?
printf '%s\n' "$status" > "$out/rollback.status"
test "$status" -eq 0
../build/p694_fault_test "$source_path" "$out/named.c" > "$out/named.stdout" 2> "$out/named.stderr" || status=$?
printf '%s\n' "$status" > "$out/named.status"
test "$status" -eq 0
