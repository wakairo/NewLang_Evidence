#!/bin/bash
set -euo pipefail
ev=$(cd -- "$(dirname "$0")/.." && pwd)
built=$(cd -- "${1:?Build root}" && pwd)
out=${2:?New output directory}
clang=${CLANG:-clang-19}
clang=$(command -v "$clang")
export CLANG="$clang"
mkdir "$out"
(cd "$ev" && sha256sum -c MANIFEST.sha256)
(cd "$ev/inputs" && sha256sum -c ../CONTROL-INPUTS.sha256)
export LC_ALL=C
ulimit -c 0
bash "$ev/tools/taken.sh" "$built" "$out/taken" >"$out/taken.tsv"
cmp "$ev/results/taken.tsv" "$out/taken.tsv"
echo 'Reproduced the strict Clang regression.'
for side in base head; do
    bin="$built/build-$side/newlangc"
    python3 -B "$ev/tools/controls.py" "$bin" "$clang" "$ev/inputs" \
        "$ev/tools/allocator.c" "$out/controls-$side" >"$out/controls-$side.tsv"
    cmp "$ev/results/controls-$side.tsv" "$out/controls-$side.tsv"
    if test "${FULL_PUBLIC:-0}" = 1; then
        src="$built/sources/$side"
        python3 -B "$ev/tools/ledger.py" "$bin" "$ev/advisor" "$ev/PUBLIC.tsv" \
            "$out/public-$side" >"$out/public-$side.tsv"
        cmp "$ev/results/public-$side.tsv" "$out/public-$side.tsv"
        python3 -B "$src/ci/minimum/corpus.py" "$bin" --record >"$out/lower-$side.tsv"
        cmp "$ev/results/lower-$side.tsv" "$out/lower-$side.tsv"
    fi
done
echo 'Matched all recorded measures in the selected replay.'
