#!/usr/bin/env bash
set -euo pipefail
root=$PWD
record=$(realpath ../p2134-next-caller/run-recorded.sh)
test "$(git -C source rev-parse HEAD)" = 6d0e2d7fbe4780fad1889c5fc38d2f9204467dea
test -z "$(git -C source status --porcelain)"
test "$(cat raw/base/build.status)" = 0
mkdir first/public raw/base/public
while IFS=$'\t' read -r name path _; do
    git -C source show "HEAD:$path" > "first/public/$name.nl"
    cmp "first/public/$name.nl" "source/$path"
done < first/public-cases.tsv
sha256sum first/public-cases.tsv first/public/*.nl > first/public.sha256
compiler="$root/local/newlangc-base"
out="$root/raw/base/public"
printf 'case\tcheck\tc17\tdiagnostic\n' > "$out/outcomes.tsv"
while IFS=$'\t' read -r name path check_expected emit_expected diagnostic; do
    args=("$root/first/public/$name.nl")
    check=0
    emit=0
    bash "$record" "$out/$name.check" "$compiler" --check "${args[@]}" || check=$?
    bash "$record" "$out/$name.c17" "$compiler" "${args[@]}" || emit=$?
    printf '%s\t%d\t%d\t%s\n' "$name" "$check" "$emit" "$diagnostic" >> "$out/outcomes.tsv"
    test "$check" -eq "$check_expected"
    test "$emit" -eq "$emit_expected"
    if [[ "$check" != 0 ]]; then test ! -s "$out/$name.check.stdout"; fi
    if [[ "$emit" != 0 ]]; then test ! -s "$out/$name.c17.stdout"; fi
    if [[ "$diagnostic" != "-" ]]; then rg -q -F "[$diagnostic]" "$out/$name.c17.stderr"; fi
done < first/public-cases.tsv
test -z "$(git -C source status --porcelain)"
cat "$out/outcomes.tsv"
