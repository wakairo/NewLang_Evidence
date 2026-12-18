#!/usr/bin/env bash
set -euo pipefail

root=$(cd "$(dirname "$0")" && pwd)
mode=$1
export PATH="/workspace/newlang-tools/bin:$PATH"
export TMPDIR="$root/temp"
case "$mode" in
    normal)
        targets=(newlangc p2227_observe p2119_owned p694_fault_test
                 p679_public_probe local_root_test fixed_field_test)
        tests='^(p2316_|p2311_|p2307_|p2227_route7|p2304_contracts|p679_|p187[58]_|local_root_|fixed_field_|cli\.check_source)'
        ;;
    address)
        export ASAN_OPTIONS=detect_leaks=1:halt_on_error=1
        targets=(newlangc p2227_observe p2119_owned p694_fault_test)
        tests='^p2316_'
        ;;
    undefined)
        export UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1
        targets=(newlangc p2227_observe)
        tests='^p2316_(integer_ref_helpers|pointer_storage_lifetime)\.integration$'
        ;;
    *) exit 2 ;;
esac

test -z "$(git -C "$root/../source" status --porcelain)"
{
    date -u +%FT%TZ
    git -C "$root/../source" show -s --format='%H %T %P' HEAD
    printf '%s\n' "$tests"
} > "$root/raw/final-$mode-pin.txt"

cmake --build "$root/$mode-build" --parallel 6 --target "${targets[@]}" \
    > "$root/raw/final-$mode-build.log" 2>&1
ctest --test-dir "$root/$mode-build" --output-on-failure -j 2 \
    --output-junit "$root/raw/final-$mode.xml" -R "$tests" \
    > "$root/raw/final-$mode-ctest.log" 2>&1
date -u +%FT%TZ >> "$root/raw/final-$mode-pin.txt"
test -z "$(git -C "$root/../source" status --porcelain)"
