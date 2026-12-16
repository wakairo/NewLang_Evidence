#!/usr/bin/env bash
set -euo pipefail
out=/workspace/scratch/p2297-candidate-chain/final-fault
test "$(git rev-parse HEAD^{tree})" = 34f08858c1be3258941ff87b6ebe453b55ae77b8
fixture=tests/p2297/exit-candidates.pank
status=0
../build/p2119_owned rollback "$fixture" > "$out/rollback.stdout" 2> "$out/rollback.stderr" || status=$?
printf '%s\n' "$status" > "$out/rollback.status"
test "$status" -eq 0
../build/p694_fault_test "$fixture" "$out/named.c" > "$out/named.stdout" 2> "$out/named.stderr" || status=$?
printf '%s\n' "$status" > "$out/named.status"
test "$status" -eq 0
