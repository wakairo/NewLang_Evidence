#!/usr/bin/env bash
set -eu
case_name=$1
level=$2
expected=$3
./run-record.sh "$case_name" "original-build-O$level" gcc -std=c17 -pedantic-errors -Wall -Wextra "-O$level" "raw/$case_name/emitted.c" -o "build/$case_name-original-O$level"
test "$(cat "raw/$case_name/original-build-O$level.exit")" -eq 0
./run-record.sh "$case_name" "original-run-O$level" "build/$case_name-original-O$level"
test "$(cat "raw/$case_name/original-run-O$level.exit")" -eq 0
./run-record.sh "$case_name" "witness-build-O$level" gcc -std=c17 -pedantic-errors -Wall -Wextra "-O$level" "raw/$case_name/witness.c" -o "build/$case_name-witness-O$level"
test "$(cat "raw/$case_name/witness-build-O$level.exit")" -eq 0
./run-record.sh "$case_name" "witness-run-O$level" "build/$case_name-witness-O$level"
test "$(cat "raw/$case_name/witness-run-O$level.exit")" -eq 0
diff -u <(printf '%s\n' "$expected") "raw/$case_name/witness-run-O$level.stdout"
