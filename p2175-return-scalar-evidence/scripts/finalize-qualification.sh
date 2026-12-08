#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "$0")"
raw=raw/51441b5
for receipt in release-build release-ctest reference sanitizer-build sanitizer-tail-sweeps release-tail-sweeps address/driver undefined/driver; do
    test "$(cat "$raw/$receipt.status")" = 0
done
for execution in release-execution address/execution undefined/execution; do
    count=124
    if [[ "$execution" == release-execution ]]; then
        count=1481
    fi
    jq -e --argjson expected "$count" '
        .selected == $expected and .observed == $expected and .duplicates == 0 and
        (.failed + .skipped + .missing + .unexpected | length) == 0
    ' "$raw/$execution.json" >/dev/null
done
sha256sum --check "$raw/release-binary.sha256"
sha256sum --check "$raw/address/binary.sha256"
sha256sum --check "$raw/undefined/binary.sha256"
sha256sum --check raw/first/inputs.sha256
sha256sum --check raw/first/binary/sha256.txt
rg -q '^PASS whole-tree clang-format' "$raw/format.log"
rg -q '^100% tests passed' "$raw/release-ctest.log"
rg -q '^100% tests passed' "$raw/address/ctest.log"
rg -q '^100% tests passed' "$raw/undefined/ctest.log"
test -s "$raw/observed/return-operands.stdout"

{
    cat qualification-template.md
    printf '\n## Complete local qualification\n\n'
    printf 'The CMake dependency and CTest selection audit records '
    cat "$raw/impact.log"
    printf '\n'
    printf -- '- Release with both T991 sidecars passed 1,481/1,481. %s\n' "$(rg '^Total Test time' "$raw/release-ctest.log")"
    printf -- '- ASan/LSan passed 124/124. %s\n' "$(rg '^Total Test time' "$raw/address/ctest.log")"
    printf -- '- UBSan passed 124/124. %s\n' "$(rg '^Total Test time' "$raw/undefined/ctest.log")"
    printf -- '- The added scalar rollback, P605/P634 history and native tests, P990 negatives, and frozen R and no-clobber checks passed on the registered selections.\n'
    printf -- '- The two supplemental prior-source allocation sweeps passed in Release, ASan/LSan and UBSan. Whole-tree pinned clang-format passed.\n'
    printf '\nThe local sanitizer selection excludes CTests outside the 124 registered names in `sanitizer-tests.txt`. The whole normal registry includes those other tests. Hosted CI is a separate observation.\n'
} > "$raw/qualification.md"
date -u +%FT%TZ > "$raw/qualification-finished.txt"
