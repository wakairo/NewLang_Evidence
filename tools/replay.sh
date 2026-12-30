#!/bin/bash
set -euo pipefail
ev=$(cd -- "$(dirname "$0")/.." && pwd)
built=$(cd -- "${1:?Pass verified builds}" && pwd)
out=${2:?Pass new output directory}
clang=${CLANG:-clang}
clang=$(command -v "$clang")
mkdir "$out"
(cd "$ev" && sha256sum -c MANIFEST.sha256)
(cd "$ev/public" && sha256sum -c SHA256SUMS)
export LC_ALL=C
ulimit -c 0
for side in base head; do
    bin="$built/build-$side/newlangc"
    src="$built/sources/$side"
    python3 -B "$ev/tools/public.py" "$bin" "$ev/public" "$out/public-$side" "$clang" "$side" >"$out/public-$side.tsv"
    cmp "$ev/results/public-$side.tsv" "$out/public-$side.tsv"
    gzip -dc "$ev/results/public-$side.json.gz" >"$out/archived-$side.json"
    python3 -B "$ev/tools/compare-public.py" "$out/archived-$side.json" "$out/public-$side/matrix.json"
    for mode in normal san; do
        opts=()
        if test "$mode" = san; then opts=(--san); fi
        name="fixed-$side-$mode"
        python3 -B "$ev/tools/verify.py" "$bin" "$ev/fixed/groups" head             "$ev/tools/trace.c" "$out/$name" "${opts[@]}"
        gzip -dc "$ev/results/$name.json.gz" >"$out/$name/archived.json"
        python3 -B "$ev/tools/compare.py" "$out/$name/archived.json" "$out/$name/matrix.json"
    done
    python3 -B "$ev/tools/exits.py" "$bin" "$ev/exits" "$ev/public/allocator.c"         "$out/exits-$side" "$clang" >"$out/exits-$side.tsv"
    cmp "$ev/results/exits-$side.tsv" "$out/exits-$side.tsv"
    python3 -B "$src/tests/p2557/holding.py" "$bin" "$clang" none
done
python3 -B "$ev/tools/measure-observed.py" "$built/build-head/newlangc"     "$built/build-observed/newlangc" "$ev/fixed/groups" "$ev/public" "$out/observed"
cmp "$ev/results/observed.tsv" "$out/observed/observed.tsv"
if test "${FULL_CORPUS:-0}" = 1; then
    for side in base head; do
        src="$built/sources/$side"
        bin="$built/build-$side/newlangc"
        python3 -B "$src/ci/minimum/corpus.py" "$bin" --record >"$out/lower-$side.tsv"
        cmp "$ev/results/lower-$side.tsv" "$out/lower-$side.tsv"
        python3 -B "$ev/tools/check-corpus.py" "$bin" "$src" >"$out/check-all-$side.tsv"
        cmp "$ev/results/check-all-$side.tsv" "$out/check-all-$side.tsv"
    done
fi
