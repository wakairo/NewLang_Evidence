#!/bin/bash
set -u
tool=$1
cohort=$2
shift 2
for s in "$@"; do
    t=${s%.nl}
    name="$cohort-$t"
    "$tool" --contracts=check --check "$s" > "$name.check.out" 2> "$name.check.err"
    code=$?
    printf '%s CHECK %s\n' "$name" "$code"
    if [[ $code -ne 0 ]]; then cat "$name.check.err"; continue; fi
    "$tool" --contracts=check "$s" > "$name.c" 2> "$name.emit.err"
    code=$?
    printf '%s C17 %s\n' "$name" "$code"
    if [[ $code -ne 0 ]]; then cat "$name.emit.err"; continue; fi
    for opt in 0 2; do
        gcc -std=c17 -Wall -Wextra -Wpedantic -Werror -O"$opt" "$name.c" -o "$name-O$opt";
        rc=$?
        printf '%s build O%s %s\n' "$name" "$opt" "$rc"
        if [[ $rc -ne 0 ]]; then continue; fi
        "./$name-O$opt"
        printf '%s native O%s %s\n' "$name" "$opt" "$?"
    done
done
