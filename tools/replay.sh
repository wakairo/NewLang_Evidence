#!/bin/bash
set -euo pipefail
ev=$(cd -- "$(dirname "$0")/.." && pwd)
built=$(cd -- "${1:?Pass verified builds}" && pwd)
out=${2:?Pass new output directory}
mkdir "$out"
(cd "$ev" && sha256sum -c INPUTS.sha256 && sha256sum -c MANIFEST.sha256)
export LC_ALL=C
ulimit -c 0
for r in base head san; do
    side=$r
    opts=()
    if test "$r" = san; then side=head; opts=(--san); fi
    python3 -B "$ev/tools/verify.py" "$built/build-$side/newlangc" "$ev/groups" "$side" "$ev/tools/trace.c" "$out/$r" "${opts[@]}"
    gzip -dc "$ev/results/$r.json.gz" >"$out/$r/archived.json"
    python3 -B "$ev/tools/compare.py" "$out/$r/archived.json" "$out/$r/matrix.json"
done
bash "$ev/tools/process-proof.sh" "$out/proof" "$built" "$ev"
python3 -B "$ev/tools/verify-proof.py" "$out/proof" "$ev"
for side in base head; do
    python3 -B "$built/sources/$side/tests/p2557/holding.py" "$built/build-$side/newlangc" gcc-14 none
done
