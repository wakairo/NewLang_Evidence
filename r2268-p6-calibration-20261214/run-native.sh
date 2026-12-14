#!/usr/bin/env bash
set -eu
r4_case=$1
level=$2
expected=$3
./run-record.sh "$r4_case" "original-build-O$level" gcc -std=c17 -pedantic-errors -Wall -Wextra "-O$level" "raw/$r4_case/emitted.c" -o "build/$r4_case-original-O$level"
test "$(cat "raw/$r4_case/original-build-O$level.exit")" -eq 0
./run-record.sh "$r4_case" "original-run-O$level" "build/$r4_case-original-O$level"
test "$(cat "raw/$r4_case/original-run-O$level.exit")" -eq 0
./run-record.sh "$r4_case" "witness-build-O$level" gcc -std=c17 -pedantic-errors -Wall -Wextra "-O$level" "raw/$r4_case/witness.c" -o "build/$r4_case-witness-O$level"
test "$(cat "raw/$r4_case/witness-build-O$level.exit")" -eq 0
./run-record.sh "$r4_case" "witness-run-O$level" "build/$r4_case-witness-O$level"
test "$(cat "raw/$r4_case/witness-run-O$level.exit")" -eq 0
diff -u <(printf '%s\n' "$expected") "raw/$r4_case/witness-run-O$level.stdout"
