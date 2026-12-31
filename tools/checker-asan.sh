#!/bin/bash
set -euo pipefail
ev=$(cd -- "$(dirname "$0")/.." && pwd)
binary=${1:?ASan-instrumented newlangc}
out=${2:?New log directory}
mkdir "$out"
export LC_ALL=C
export ASAN_OPTIONS=detect_leaks=1
for case in and-right or-right different-c17 different-c17-p selected-owner-field unknown-copy-owner-score; do
    for entry in check emit; do
        options=(--check)
        expected=0
        if test "$entry" = emit; then
            options=(--emit-c17-to "$out/$case.c")
            case "$case" in different-c17*) expected=4 ;; esac
        fi
        result=0
        "$binary" "${options[@]}" "$ev/inputs/$case.nl" >"$out/$case-$entry.stdout" 2>"$out/$case-$entry.stderr" || result=$?
        test "$result" = "$expected"
        if test "$result" = 0; then
            test ! -s "$out/$case-$entry.stderr"
        else
            rg -F 'owner continuations need different C17 plans' "$out/$case-$entry.stderr" >/dev/null
            test ! -e "$out/$case.c"
        fi
        if rg -i 'AddressSanitizer|LeakSanitizer' "$out/$case-$entry.stderr"; then exit 1; fi
        printf '%s\t%s\t%s\n' "$case" "$entry" "$result"
    done
done
