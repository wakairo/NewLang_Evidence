#!/usr/bin/env bash
set -euo pipefail
mode=$1
workers=$2
export PATH="/workspace/newlang-tools/bin:$PATH" TMPDIR="$PWD/temp"
TIMEFORMAT='elapsed %R s'
test -z "$(git -C source status --porcelain)"
{
    git -C source show -s --format='%H %T %P' HEAD
    date -u +%FT%TZ
} >"raw/$mode-qualified-pin.txt"
case "$mode" in
    normal)
        targets=(newlangc p2227_observe p2119_owned p694_fault_test
                 p679_public_probe local_root_test fixed_field_test)
        tests='^(p2316_|p2311_|p2307_|p2227_route7|p2304_contracts|p679_|p187[58]_|local_root_|fixed_field_|cli\.check_source)'
        ;;
    address)
        export ASAN_OPTIONS=detect_leaks=1:halt_on_error=1
        targets=(newlangc p2227_observe p2119_owned p694_fault_test)
        tests='^(p2316_|local_root_checked_c\.integration|fixed_field_checked_c\.integration)'
        ;;
    undefined)
        export UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1
        targets=(newlangc p2227_observe)
        tests='^(p2316_integer_ref_helpers\.integration|p2311_integer_loan_control\.integration)$'
        ;;
esac
printf '%s\n' "$tests" >"raw/$mode-ctest-selection.txt"
{ time cmake --build "$mode-build" --parallel "$workers" --target "${targets[@]}"; } >"raw/final-$mode-build.log" 2>&1
{ time ctest --test-dir "$mode-build" --output-on-failure -j2 --output-junit "$PWD/raw/final-$mode.xml" -R "$tests"; } >"raw/final-$mode.log" 2>&1
date -u +%FT%TZ >>"raw/$mode-qualified-pin.txt"
test -z "$(git -C source status --porcelain)"
