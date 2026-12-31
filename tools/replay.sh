#!/bin/bash
set -euo pipefail
ev=$(cd -- "$(dirname "$0")/.." && pwd)
built=$(cd -- "${1:?Build root}" && pwd)
prior=$(cd -- "${2:?Verified previous F evidence tree}" && pwd)
out=${3:?New output directory}
clang=$(command -v "${CLANG:-clang-19}")
mkdir "$out"
export LC_ALL=C
ulimit -c 0
(cd "$ev" && sha256sum -c MANIFEST.sha256)
(cd "$ev/inputs" && sha256sum -c ../INPUTS.sha256)
test "$(git -C "$prior" rev-parse HEAD)" = f27f58167eafe85805a4d685bd2348f88dbed885
(cd "$prior" && sha256sum -c MANIFEST.sha256)
for side in base head; do
    python3 -B "$ev/tools/matrix.py" "$built" "$clang" "$ev/inputs" \
        "$prior/tools/allocator.c" "$out/matrix-$side" "$side" >"$out/matrix-$side.tsv"
    cmp "$ev/results/matrix-$side.tsv" "$out/matrix-$side.tsv"
done
python3 -B "$ev/tools/measure-plans.py" "$built" "$ev/inputs" "$out/observed" >"$out/plans.tsv"
cmp "$ev/results/plans.tsv" "$out/plans.tsv"
bin="$built/build-head/newlangc"
if test "${FULL_PUBLIC:-0}" = 1; then
    for mode in none address; do
        python3 -B "$built/sources/head/tests/p2557/holding.py" "$bin" "$clang" "$mode"
    done
    python3 -B "$prior/tools/ledger.py" "$bin" "$prior/advisor" "$prior/PUBLIC.tsv" \
        "$out/public" >"$out/public.tsv"
    cmp "$ev/results/public.tsv" "$out/public.tsv"
    for side in base head; do
        python3 -B "$built/sources/$side/ci/minimum/corpus.py" "$built/build-$side/newlangc" \
            --record >"$out/lower-$side.tsv"
        cmp "$ev/results/lower-$side.tsv" "$out/lower-$side.tsv"
    done
fi
echo 'Matched the versioned control matrices and actual staged C17 plans.'
