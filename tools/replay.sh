#!/bin/bash
set -euo pipefail
ev=$(cd -- "$(dirname -- "$0")/.." && pwd)
built=$(cd -- "${1:?Verified build root}" && pwd)
out=${2:?New results directory}
clang=$(command -v "${CLANG:-clang-19}")
mkdir "$out"
out=$(cd -- "$out" && pwd)
export LC_ALL=C
ulimit -c 0
(cd "$ev" && sha256sum -c INPUTS.sha256)
for side in base head; do
    python3 -B "$ev/tools/controls.py" "$built" "$side" "$ev/inputs" "$ev/tools/allocator.c" \
        "$clang" "$out/controls-$side" >"$out/controls-$side.tsv" &
    controls=$!
    python3 -B "$ev/tools/controls.py" "$built" "$side" "$ev/extra" "$ev/tools/allocator.c" \
        "$clang" "$out/extra-$side" >"$out/extra-$side.tsv" &
    extra=$!
    python3 -B "$ev/tools/programs.py" "$built/build-$side/newlangc" "$ev/extra" \
        "$ev/tools/allocator.c" "$clang" "$out/program-$side" >"$out/program-$side.tsv" &
    programs=$!
    python3 -B "$ev/tools/corpus.py" "$built/build-$side/newlangc" "$ev/public/advisor" \
        "$ev/public/baseline.tsv" "$out/public-$side" >"$out/public-$side.tsv" &
    public=$!
    wait "$controls"
    wait "$extra"
    wait "$programs"
    wait "$public"
done
if [[ -e "$ev/results/controls-head.tsv" ]]; then
    for side in base head; do
        for group in controls extra program public; do
            cmp "$ev/results/$group-$side.tsv" "$out/$group-$side.tsv"
        done
    done
fi
