#!/usr/bin/env bash
set -euo pipefail

product_area=$(cd -- "$(dirname -- "$0")" && pwd)
export PATH="/workspace/newlang-tools/bin:$PATH"
source_tree="$product_area/profile-source"
raw="$product_area/raw/c6c112c"
old="$product_area/raw/26b9af5/p990-audit"
read -r build_dir < "$raw/release-paths.txt"
compiler="$build_dir/newlangc"
capture="$product_area/../source-law-repair/capture.py"
test "$(git -C "$source_tree" rev-parse HEAD)" = c6c112c5c621bd755428e919b14dc98b1e5ff440
git -C "$source_tree" diff --exit-code a3e81e04e6374aaeedb3f590cc5435bf0ceb44b9 HEAD -- tests/p990

output="$raw/p990-audit"
mkdir "$output"
python3 -B "$source_tree/tests/p990/run.py" "$compiler" /usr/bin/gcc none \
    "$source_tree/tests/p990" negative > "$output/negative.log" 2>&1

for control in both-change ordinary-only; do
    cp "$old/$control.nl" "$output/"
    python3 -B "$capture" "$output/$control-check" -- \
        "$compiler" --check "$output/$control.nl"
    jq -e '.returncode == 0 and .stdout_bytes == 0 and .stderr_bytes == 0' \
        "$output/$control-check.json" >/dev/null
done

input="$source_tree/tests/p990/sources/negative_bad_branch.nl"
cmp "$input" "$old/source.nl"
for output_mode in check emit named; do
    args=()
    if [[ "$output_mode" == check ]]; then
        args+=(--check)
    elif [[ "$output_mode" == named ]]; then
        printf '%s\n' 'P990 preserved old artifact' > "$output/previous.c"
        stat -c '%d %i %s' "$output/previous.c" > "$output/file-before.stat"
        args+=(--emit-c17-to "$output/previous.c")
    fi
    python3 -B "$capture" "$output/p990-$output_mode" -- \
        "$compiler" "${args[@]}" "$input"
    jq -e '.returncode == 3 and .stdout_bytes == 0' \
        "$output/p990-$output_mode.json" >/dev/null
    rg -q 'P6-JOIN-PRECISION' "$output/p990-$output_mode.stderr"
done
stat -c '%d %i %s' "$output/previous.c" > "$output/file-after.stat"
cmp "$output/file-before.stat" "$output/file-after.stat"
cmp "$old/first.c" "$output/previous.c"
printf '%s\n' 'P990 CHECK and both C17 modes retain the historical refusal; both legal controls pass CHECK.'
