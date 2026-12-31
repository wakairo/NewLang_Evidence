#!/bin/bash
set -euo pipefail
ev=$(cd -- "$(dirname "$0")/.." && pwd)
built=$(cd -- "${1:?Build root}" && pwd)
prior=$(cd -- "${2:?Fixed public F evidence tree}" && pwd)
out=${3:?New output directory}
clang=$(command -v "${CLANG:-clang-19}")
mkdir "$out"
export LC_ALL=C
export ASAN_OPTIONS=detect_leaks=1
ulimit -c 0
(cd "$ev" && sha256sum -c MANIFEST.sha256)
(cd "$ev/inputs" && sha256sum -c ../INPUTS.sha256)
test "$(git -C "$prior" rev-parse HEAD)" = f27f58167eafe85805a4d685bd2348f88dbed885
(cd "$prior" && sha256sum -c MANIFEST.sha256)
bin="$built/build-head/newlangc"
src="$built/sources/head"
python3 -B "$src/tests/p2557/after_calls.py" "$bin" >"$out/after-calls"
cmp "$ev/results/after-calls-head" "$out/after-calls"
python3 -B "$ev/tools/matrix.py" "$built" "$clang" "$ev/inputs" "$prior/tools/allocator.c" \
    "$out/matrix" head >"$out/matrix.tsv"
cmp "$ev/results/matrix.tsv" "$out/matrix.tsv"
for entry in check emit; do
    rg -F 'note[UNENTERED-ARM]' "$out/matrix/swap-known-false/$entry.stderr" >/dev/null
    rg -F 'SPAN-ELEMENT-BOUNDS' "$out/matrix/swap-unknown-bool/$entry.stderr" >/dev/null
done
python3 -B "$ev/tools/measure-paths.py" "$built" "$ev/inputs" "$out/paths" >"$out/paths.tsv"
cmp "$ev/results/paths.tsv" "$out/paths.tsv"
if test "${CHECKER_ASAN:-0}" = 1; then
    san="$built/build-head-asan/newlangc"
    python3 -B "$src/tests/p2557/after_calls.py" "$san" >"$out/after-calls-asan"
    cmp "$ev/results/after-calls-head-asan" "$out/after-calls-asan"
    python3 -B "$src/tests/p2557/holding.py" "$san" "$clang" address
fi
if test "${FULL_PUBLIC:-0}" = 1; then
    python3 -B "$prior/tools/ledger.py" "$bin" "$prior/advisor" "$prior/PUBLIC.tsv" \
        "$out/public" >"$out/public.tsv"
    cmp "$ev/results/public.tsv" "$out/public.tsv"
    python3 -B "$src/ci/minimum/corpus.py" "$bin" --record >"$out/lower.tsv"
    cmp "$ev/results/lower-head.tsv" "$out/lower.tsv"
fi
echo 'Reproduced the final swap pair, public control matrix and staged C17 behavior.'
