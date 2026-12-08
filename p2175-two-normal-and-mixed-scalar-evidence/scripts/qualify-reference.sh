#!/usr/bin/env bash
set -euo pipefail

area=$(cd -- "$(dirname -- "$0")" && pwd)
cd "$area"
source ../source/.deps/activate.sh
export PATH="/workspace/newlang-tools/bin:$PATH"
head=$(git -C source rev-parse HEAD)
test "$head" = cdb458e70a6ceb41c99a9aa06520246df4a3fca5
test -z "$(git -C source status --porcelain)"
raw="$area/raw/${head:0:7}"
read -r build < "$raw/release-path.txt"
read -r predecessor < "$area/raw/first/build-path.txt"
compiler="$build/newlangc"
original="$predecessor/newlangc"
capture="$area/../source-law-repair/capture.py"
previous="$area/../return-scalar-repair"
reference="$area/../raw/qualification-repaired"
mixed="$area/../mixed-edge-repair"
metadata="$area/../product-field-repair"
read -r frozen_pin < "$area/raw/first/frozen.git"
git -C source diff --exit-code 51441b5 HEAD -- tests/r-trial8-check-if

if [[ "${1:-reference}" == rollback ]]; then
    frozen="$reference/gate-original/tests/r-trial8-check-if"
    "$build/p2119_owned" rollback source/tests/p2175/return-both-updates.nl \
        > "$raw/return-both-updates-rollback.log" 2>&1
    "$build/p2119_owned" rollback "$frozen/mixed-return.nl" \
        > "$raw/mixed-return-rollback.log" 2>&1
    exit 0
fi
test "${1:-reference}" = reference
mkdir "$raw/frozen-r" "$raw/frozen-source" "$raw/old-c17" "$raw/legacy-c17" "$raw/observed"
git -C source archive "$frozen_pin" tests/r-trial8-check-if | tar -x -C "$raw/frozen-source"
frozen="$raw/frozen-source/tests/r-trial8-check-if"
cmp first/unilateral.nl "$frozen/unilateral.nl"
cmp "$area/raw/first/frozen-observe.c" "$frozen/observe.c"
cmp "$area/raw/first/frozen-oracle.md" "$frozen/ORACLE.md"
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
for sample in one_true one_false both_true both_false repeated_true repeated_false; do
    input="source/tests/p713/$sample.nl"
    for pin in before after; do
        cli="$compiler"
        if [[ "$pin" == before ]]; then
            cli="$original"
        fi
        prefix="$raw/legacy-c17/$sample-$pin"
        python3 -B "$capture" "$prefix" -- "$cli" "$input"
        jq -e '.returncode == 0 and .stdout_bytes > 0 and .stderr_bytes == 0' "$prefix.json" >/dev/null
    done
    cmp "$raw/legacy-c17/$sample-before.stdout" "$raw/legacy-c17/$sample-after.stdout"
    sha256sum "$raw/legacy-c17/$sample-after.stdout"
done > "$raw/legacy-c17-equality.log"
python3 -B ../native-matrix.py "$compiler" "$raw/native" "$NEWLANG_SDK_ROOT/bin/clang" "$area/source" \
    > "$raw/native.log" 2>&1

libs=(newlang_semantic newlang_checked newlang_parser newlang_diagnostic newlang_syntax newlang_lexer newlang_source)
for i in "${!libs[@]}"; do
    libs[i]="$build/lib${libs[i]}.a"
done
for spec in normal:first/observe-paired.c returns:"$previous/first/observe.c" quantity:observe-quantities.c general:observe-profiles.c main:observe-main.c; do
    name="${spec%%:*}"
    file="${spec#*:}"
    binary="$raw/observed/$name"
    python3 -B "$capture" "$binary-build" -- /usr/bin/gcc -std=c17 -O3 -DNDEBUG \
        -Wall -Wextra -Werror -Wpedantic -Isource/include -Isource/src -Isource/tests/support \
        "$file" "${libs[@]}" -o "$binary"
    test -x "$binary"
done
python3 -B "$capture" "$raw/observed/general-before-build" -- /usr/bin/gcc -std=c17 -O3 -DNDEBUG \
    -Wall -Wextra -Werror -Wpedantic -Isource/include -Isource/src -Isource/tests/support \
    observe-profiles.c "$predecessor"/libnewlang_{semantic,checked,parser,diagnostic,syntax,lexer,source}.a \
    -o "$raw/observed/general-before"
test -x "$raw/observed/general-before"
python3 -B "$capture" "$raw/observed/main-before-build" -- /usr/bin/gcc -std=c17 -O3 -DNDEBUG \
    -Wall -Wextra -Werror -Wpedantic -Isource/include -Isource/src -Isource/tests/support \
    observe-main.c "$predecessor"/libnewlang_{semantic,checked,parser,diagnostic,syntax,lexer,source}.a \
    -o "$raw/observed/main-before"
test -x "$raw/observed/main-before"
sha256sum "$compiler" "$raw/observed/"{normal,returns,quantity,general,main,general-before,main-before} "${libs[@]}" \
    > "$raw/compiler-observers.sha256"

for sample in unilateral contrast; do
    input="first/$sample.nl"
    prefix="$raw/observed/$sample"
    python3 -B "$capture" "$prefix-check" -- "$compiler" --check "$input"
    jq -e '.returncode == 0 and .stdout_bytes == 0 and .stderr_bytes == 0' "$prefix-check.json" >/dev/null
    python3 -B "$capture" "$prefix" -- "$raw/observed/normal" "$input"
    jq -e '.returncode == 0 and .stderr_bytes == 0' "$prefix.json" >/dev/null
    test "$(rg -c 'getter=1 status=0' "$prefix.stdout")" = 2
    test "$(rg -c 'event_getter=1 event_status=0' "$prefix.stdout")" = 2
    sed 's/status=3/status=0/g' "$area/raw/first/$sample-paired.stdout" | cmp - "$prefix.stdout"
done

for sample in original comparison mixed-original mixed-comparison all-return-scalars; do
    input="$previous/first/$sample.nl"
    if [[ "$sample" == all-return-scalars ]]; then
        input="source/tests/p2175/$sample.nl"
    fi
    prefix="$raw/observed/return-$sample"
    python3 -B "$capture" "$prefix" -- "$raw/observed/returns" "$input"
    jq -e '.returncode == 0 and .stderr_bytes == 0' "$prefix.json" >/dev/null
    cmp "$prefix.stdout" "$previous/raw/51441b5/observed/$sample.stdout"
done
python3 -B "$capture" "$raw/observed/quantity-facts" -- "$raw/observed/quantity" \
    source/tests/p2175/two-normal-scalars.nl
jq -e '.returncode == 0 and .stderr_bytes == 0' "$raw/observed/quantity-facts.json" >/dev/null

for sample in both-change ordinary-only; do
    prefix="$raw/observed/p990-$sample"
    input="$metadata/raw/26b9af5/p990-audit/$sample.nl"
    python3 -B "$capture" "$prefix" -- "$compiler" --check "$input"
    jq -e '.returncode == 0 and .stdout_bytes == 0 and .stderr_bytes == 0' "$prefix.json" >/dev/null
done
for pin in before after; do
    cli="$compiler"
    if [[ "$pin" == before ]]; then
        cli="$original"
    fi
    prefix="$raw/observed/p990-boundary-$pin"
    python3 -B "$capture" "$prefix" -- "$cli" --check "$mixed/first/p990-boundary.nl"
    jq -e '.returncode == 3 and .stdout_bytes == 0' "$prefix.json" >/dev/null
    rg -q ':44:9-44:30:.*P6-JOIN-PRECISION' "$prefix.stderr"
done
cmp "$raw/observed/p990-boundary-before.stderr" "$raw/observed/p990-boundary-after.stderr"

python3 -B audit-scalar-replay.py "$original" "$compiler" "$area/raw/first/observe-paired" "$raw/observed/normal" \
    "$raw/scalar-replay-audit" > "$raw/scalar-replay-audit.log" 2>&1
python3 -B audit-mixed-local.py "$original" "$compiler" "$raw/observed/main-before" \
    "$raw/observed/main" "$raw/mixed-local-audit" > "$raw/mixed-local-audit.log" 2>&1
python3 -B verify-output.py "$original" "$compiler" "$raw/output-controls" \
    > "$raw/output-controls.log" 2>&1
python3 -B audit-profiles.py "$original" "$compiler" "$raw/observed/general-before" \
    "$raw/observed/general" "$raw/profile-audit" \
    > "$raw/profile-audit.log" 2>&1
