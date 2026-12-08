#!/usr/bin/env bash
set -euo pipefail

area=$(cd -- "$(dirname -- "$0")" && pwd)
cd "$area"
source ../source/.deps/activate.sh
export PATH="/workspace/newlang-tools/bin:$PATH"
head=$(git -C source rev-parse HEAD)
test "$head" = 47c6bcca6602a079ff34966389b02ed26d16be14
test -z "$(git -C source status --porcelain)"
raw="$area/raw/${head:0:7}"
read -r build < "$raw/release-path.txt"
compiler="$build/newlangc"
capture="$area/../source-law-repair/capture.py"
reference="$area/../raw/qualification-repaired"
frozen="$reference/gate-original/tests/r-trial8-check-if"
previous="$area/../mixed-edge-repair"
metadata="$area/../product-field-repair"
git -C source diff --exit-code a3e81e04e6374aaeedb3f590cc5435bf0ceb44b9 HEAD -- tests/r-trial8-check-if

if [[ "${1:-reference}" == rollback ]]; then
    "$build/p2119_owned" rollback source/tests/p2175/return-both-updates.nl \
        > "$raw/return-both-updates-rollback.log" 2>&1
    "$build/p2119_owned" rollback "$frozen/mixed-return.nl" \
        > "$raw/mixed-return-rollback.log" 2>&1
    exit 0
fi
test "${1:-reference}" = reference
mkdir "$raw/frozen-r" "$raw/old-c17" "$raw/observed"
python3 -B "$frozen/run.py" --compiler "$compiler" --include "$area/source/include" \
    --libraries "$build" --cc /usr/bin/gcc --scratch "$raw/frozen-r" \
    > "$raw/frozen-r.log" 2>&1

for sample in applied-join local-pair nested-change nested-if product-if scalar-continue scalar-return older-field; do
    input="$area/../first/public/$sample.nl"
    if [[ "$sample" == older-field ]]; then
        input="$frozen/$sample.nl"
    fi
    prefix="$raw/old-c17/$sample"
    python3 -B "$capture" "$prefix" -- "$compiler" "$input"
    jq -e '.returncode == 0 and .stdout_bytes > 0 and .stderr_bytes == 0' "$prefix.json" >/dev/null
    cmp "$prefix.stdout" "$reference/old-c17/$sample.final.stdout"
    sha256sum "$prefix.stdout"
done > "$raw/old-c17-equality.log"
python3 -B ../native-matrix.py "$compiler" "$raw/native" "$NEWLANG_SDK_ROOT/bin/clang" "$area/source" \
    > "$raw/native.log" 2>&1

libs=(newlang_semantic newlang_checked newlang_parser newlang_diagnostic newlang_syntax newlang_lexer newlang_source)
for i in "${!libs[@]}"; do
    libs[i]="$build/lib${libs[i]}.a"
done
observer="$raw/observed/observe"
python3 -B "$capture" "$raw/observed/build" -- /usr/bin/gcc -std=c17 -O3 -DNDEBUG \
    -Wall -Wextra -Werror -Wpedantic -Isource/include -Isource/src -Isource/tests/support \
    first/observe.c "${libs[@]}" -o "$observer"
test -x "$observer"
sha256sum "$compiler" "$observer" "${libs[@]}" > "$raw/compiler-observer.sha256"

for sample in original comparison mixed-scalar-families; do
    input="first/$sample.nl"
    if [[ "$sample" == mixed-scalar-families ]]; then
        input="source/tests/p2175/$sample.nl"
    fi
    prefix="$raw/observed/$sample"
    python3 -B "$capture" "$prefix" -- "$observer" "$input"
    jq -e '.returncode == 0 and .stderr_bytes == 0' "$prefix.json" >/dev/null
    test "$(rg -c 'issued=1 status=0' "$prefix.stdout")" = 2
done
cmp "$area/raw/first/original-observe.stdout" "$raw/observed/original.stdout"
cmp "$raw/observed/original.stdout" "$raw/observed/comparison.stdout"
python3 -B measure-family.py first/original.nl "$compiler" "$observer" "$raw/families" \
    > "$raw/family-audit.log" 2>&1
python3 -B verify-family.py "$area/raw/family-first/results.json" "$raw/families/results.json" \
    > "$raw/family-audit-verified.log" 2>&1

for sample in both-change ordinary-only; do
    prefix="$raw/observed/p990-$sample"
    input="$metadata/raw/26b9af5/p990-audit/$sample.nl"
    python3 -B "$capture" "$prefix" -- "$compiler" --check "$input"
    jq -e '.returncode == 0 and .stdout_bytes == 0 and .stderr_bytes == 0' "$prefix.json" >/dev/null
done
for sample in mixed-unit mixed-distinct-types p990-boundary; do
    input="$previous/first/$sample.nl"
    prefix="$raw/observed/$sample-check"
    python3 -B "$capture" "$prefix" -- "$compiler" --check "$input"
    if [[ "$sample" == p990-boundary ]]; then
        jq -e '.returncode == 3 and .stdout_bytes == 0' "$prefix.json" >/dev/null
        rg -q ':44:9-44:30:.*P6-JOIN-PRECISION' "$prefix.stderr"
    else
        jq -e '.returncode == 0 and .stdout_bytes == 0 and .stderr_bytes == 0' "$prefix.json" >/dev/null
    fi
done
python3 -B "$metadata/measure-field-counts.py" source/tests/p2175 "$raw/field-counts" "$compiler" \
    > "$raw/field-counts.log" 2>&1
python3 -B "$previous/measure-mixed-counts.py" "$previous/first" "$raw/mixed-field-counts" "$compiler" \
    > "$raw/mixed-field-counts.log" 2>&1
