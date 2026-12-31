#!/bin/bash
set -euo pipefail
ev=$(cd -- "$(dirname "$0")/.." && pwd)
built=$(cd -- "${1:?Verified build root}" && pwd)
out=${2:?New results directory}
clang=$(command -v "${CLANG:-clang-19}")
mkdir "$out"
export LC_ALL=C
ulimit -c 0
(cd "$ev" && sha256sum -c MANIFEST.sha256)
(cd "$ev/inputs" && sha256sum -c ../INPUTS.sha256)
for side in base head candidate; do
    python3 -B "$ev/tools/controls.py" "$built" "$side" "$ev/inputs" "$ev/public/prior/tools/allocator.c" \
        "$clang" "$out/controls-$side" >"$out/controls-$side.tsv"
    cmp "$ev/results/controls-$side.tsv" "$out/controls-$side.tsv"
done
bin="$built/build-candidate/newlangc"
trace="$built/sources/candidate/tests/p2507/trace.c"
p="$ev/public/mainline"
python3 -B "$p/replay-canonical.py" "$bin" "$trace" "$p/fixtures" >"$out/canonical.tsv"
cmp "$ev/results/canonical.tsv" "$out/canonical.tsv"
python3 -B "$p/replay-scalar-names.py" "$bin" "$trace" "$p/fixtures/driver.c" "$p/scalar-fixtures" >"$out/scalar.tsv"
cmp "$ev/results/scalar.tsv" "$out/scalar.tsv"
python3 -B "$p/replay-loops-and-five.py" "$bin" "$trace" "$ev/public/advisor" "$p/five" >"$out/loops-five.tsv"
cmp "$ev/results/loops-five.tsv" "$out/loops-five.tsv"
if test "${FULL_PUBLIC:-0}" = 1; then
    for side in base head candidate; do
        python3 -B "$ev/tools/corpus.py" "$built/build-$side/newlangc" "$ev/public/advisor" \
            "$ev/public/p/baseline.tsv" "$out/public-$side" >"$out/public-$side.tsv"
        cmp "$ev/results/public-$side.tsv" "$out/public-$side.tsv"
    done
    python3 -B "$ev/public/prior/tools/ledger.py" "$bin" "$ev/public/prior/advisor" \
        "$ev/public/prior/PUBLIC.tsv" "$out/public104" >"$out/public104.tsv"
    cmp "$ev/results/public104.tsv" "$out/public104.tsv"
fi
echo 'Matched cycle 32 independent controls and the three fixed public native replays.'
