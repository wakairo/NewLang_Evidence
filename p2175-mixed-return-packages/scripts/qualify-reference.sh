#!/usr/bin/env bash
set -euo pipefail

product_area=$(cd -- "$(dirname -- "$0")" && pwd)
source "$product_area/../source/.deps/activate.sh"
export PATH="/workspace/newlang-tools/bin:$PATH"
source_tree="$product_area/source"
head_sha=$(git -C "$source_tree" rev-parse HEAD)
test "$head_sha" = 50fe90e1ba5fb0d805049f4f1f53a616c8ac412b
raw="$product_area/raw/${head_sha:0:7}"
read -r build_dir < "$raw/release-paths.txt"
reference="$product_area/../raw/qualification-repaired"
capture="$product_area/../source-law-repair/capture.py"
compiler="$build_dir/newlangc"
git -C "$source_tree" diff --exit-code a3e81e04e6374aaeedb3f590cc5435bf0ceb44b9 HEAD -- tests/r-trial8-check-if
if [[ "${1:-reference}" == rollback ]]; then
    "$build_dir/p2119_owned" rollback "$source_tree/tests/p2175/return-both-updates.nl" \
        > "$raw/return-both-updates-rollback.log" 2>&1
    "$build_dir/p2119_owned" rollback "$reference/gate-original/tests/r-trial8-check-if/mixed-return.nl" \
        > "$raw/mixed-return-rollback.log" 2>&1
    exit 0
fi
test "${1:-reference}" = reference
mkdir "$raw/frozen-r" "$raw/old-c17" "$raw/exact-rows"

python3 -B "$reference/gate-original/tests/r-trial8-check-if/run.py" \
    --compiler "$compiler" --include "$source_tree/include" --libraries "$build_dir" \
    --cc /usr/bin/gcc --scratch "$raw/frozen-r" > "$raw/frozen-r.log" 2>&1

for sample in applied-join local-pair nested-change nested-if product-if scalar-continue scalar-return older-field; do
    input="$product_area/../first/public/$sample.nl"
    if [[ "$sample" == older-field ]]; then
        input="$reference/gate-original/tests/r-trial8-check-if/older-field.nl"
    fi
    prefix="$raw/old-c17/$sample"
    python3 -B "$capture" "$prefix" -- "$compiler" "$input"
    jq -e '.returncode == 0 and .stdout_bytes > 0 and .stderr_bytes == 0' "$prefix.json" >/dev/null
    cmp "$prefix.stdout" "$reference/old-c17/$sample.final.stdout"
    sha256sum "$prefix.stdout"
done > "$raw/old-c17-equality.log"

python3 -B "$product_area/../native-matrix.py" \
    "$compiler" "$raw/native" "$NEWLANG_SDK_ROOT/bin/clang" "$source_tree" \
    > "$raw/native.log" 2>&1

for name in mixed-unit mixed-distinct-types mixed-unchanged-edges all-return-mixed-sibling all-return-three-fields c-unchanged c-usize fields-16 fields-17 nominal-ref-target bool-field p990-boundary; do
    input="$product_area/../product-field-repair/first/$name.nl"
    case "$name" in
        mixed-unit|mixed-distinct-types|p990-boundary)
            input="$product_area/first/$name.nl"
            ;;
        mixed-unchanged-edges)
            input="$source_tree/tests/p2175/$name.nl"
            ;;
    esac
    for phase in check emit; do
        args=()
        if [[ "$phase" == check ]]; then
            args+=(--check)
            status=0
        else
            status=4
        fi
        if [[ "$name" == fields-17 || "$name" == nominal-ref-target || "$name" == p990-boundary ]]; then
            status=3
        fi
        prefix="$raw/exact-rows/$name-$phase"
        python3 -B "$capture" "$prefix" -- "$compiler" "${args[@]}" "$input"
        jq -e --argjson status "$status" \
            '.returncode == $status and .stdout_bytes == 0 and
             (if $status == 0 then .stderr_bytes == 0 else .stderr_bytes > 0 end)' \
            "$prefix.json" >/dev/null
        if [[ "$status" == 4 ]]; then
            rg -q 'V1-BACKEND-UNSUPPORTED' "$prefix.stderr"
        fi
    done
done > "$raw/exact-rows.log"
