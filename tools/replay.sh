#!/bin/bash
set -euo pipefail
ev=$(cd -- "$(dirname "$0")/.." && pwd)
built=$(cd -- "${1:?Build root}" && pwd)
prior=$(cd -- "${2:?Previously fixed F evidence checkout}" && pwd)
out=${3:?New output directory}
clang=$(command -v "${CLANG:-clang-19}")
export LC_ALL=C
ulimit -c 0
mkdir "$out"
test "$(git -C "$prior" rev-parse HEAD)" = f27f58167eafe85805a4d685bd2348f88dbed885
(cd "$ev" && sha256sum -c MANIFEST.sha256)
(cd "$prior" && sha256sum -c MANIFEST.sha256)
python3 -B "$ev/tools/emit-check.py" "$built" "$prior" "$out/emit" "$clang" >"$out/emit.tsv"
cmp "$ev/results/emit.tsv" "$out/emit.tsv"
bin="$built/build-head/newlangc"
for mode in none address; do
    python3 -B "$built/sources/head/tests/p2557/holding.py" "$bin" "$clang" "$mode"
done
python3 -B "$prior/tools/controls.py" "$bin" "$clang" "$prior/inputs" "$prior/tools/allocator.c" \
    "$out/controls" >"$out/controls.tsv"
cmp "$ev/results/controls.tsv" "$out/controls.tsv"
if test "${FULL_PUBLIC:-0}" = 1; then
    python3 -B "$prior/tools/ledger.py" "$bin" "$prior/advisor" "$prior/PUBLIC.tsv" \
        "$out/public" >"$out/public.tsv"
    cmp "$ev/results/public.tsv" "$out/public.tsv"
    python3 -B "$built/sources/head/ci/minimum/corpus.py" "$bin" --record >"$out/lower.tsv"
    cmp "$ev/results/lower.tsv" "$out/lower.tsv"
fi
echo 'Reproduced the release-call difference and the selected replay results.'
