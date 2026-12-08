#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "$0")"
raw=raw/cdb458e
for receipt in release-build release-ctest reference sanitizer-build sanitizer-tail-sweeps release-tail-sweeps address/driver undefined/driver; do
    test "$(cat "$raw/$receipt.status")" = 0
done
for execution in release-execution address/execution undefined/execution; do
    count=126
    if [[ "$execution" == release-execution ]]; then
        count=1483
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
jq -e '(.outcomes | length) == 69 and (.errors | length) == 0' \
    "$raw/scalar-replay-audit/results.json" >/dev/null
jq -e 'length == 49' "$raw/mixed-local-audit/receipts.json" >/dev/null
jq -e 'length == 20' "$raw/output-controls/receipts.json" >/dev/null
test -s "$raw/observed/quantity-facts.stdout"

{
    cat qualification-template.md
    printf '\n## Complete local qualification\n\n'
    printf 'The CMake dependency and CTest selection audit records '
    cat "$raw/impact.log"
    printf '\n'
    printf -- '- Release with both T991 sidecars passed 1,483/1,483. %s\n' "$(rg '^Total Test time' "$raw/release-ctest.log")"
    printf -- '- ASan/LSan passed 126/126. %s\n' "$(rg '^Total Test time' "$raw/address/ctest.log")"
    printf -- '- UBSan passed 126/126. %s\n' "$(rg '^Total Test time' "$raw/undefined/ctest.log")"
    printf -- '- The new two-normal and mixed local rollback groups, prior rollback, P605/P634 history, P990, frozen R, output preservation and pinned formatting passed on the registered selections.\n'
    printf -- '- Twenty inputs were compared for exit, stdout, diagnostic and named output preservation under both pins. Fifteen historical generated C outputs stayed byte-identical. Forty strict GCC/Clang O0/O2 C17/native pairs passed.\n'
    printf -- '- The two supplemental prior-source allocation sweeps passed in Release, ASan/LSan and UBSan.\n'
    printf '\nLocal sanitizer selection is the 126 names in `sanitizer-tests.txt`. The whole normal registry covers the remaining tests. Hosted CI is recorded separately.\n'
} > "$raw/qualification.md"
date -u +%FT%TZ > "$raw/qualification-finished.txt"
