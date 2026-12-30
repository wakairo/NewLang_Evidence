#!/bin/bash
set -euo pipefail
ev=$(cd -- "$(dirname "$0")/.." && pwd)
built=$(cd -- "${1:?Pass verified builds}" && pwd)
out=${2:?Pass a new output directory}
mkdir "$out"
(cd "$ev" && sha256sum -c MANIFEST.sha256 && sha256sum -c INPUTS.sha256)
export LC_ALL=C
ulimit -c 0
base="$built/build-base/newlangc"
python3 -B "$ev/tools/measure.py" "$base" "$built/build-carrier-observed/newlangc" "$ev" "$out/observed"
for t in loans publication; do
    cmp "$ev/results/$t.tsv" "$out/observed/$t.tsv"
done
python3 -B "$ev/tools/compare-omission.py" "$base" "$built/build-carrier-test-control/newlangc" "$ev" "$out/omission"
cmp "$ev/results/omission.tsv" "$out/omission/comparison.tsv"
bash "$ev/tools/build-reader.sh" "$built/sources/base" "$built/build-base" "$ev/tools/observe.c" "$out/published-reader"
python3 -B "$ev/tools/observe-all.py" "$out/published-reader" "$ev" "$out/published-observations"
mkdir "$out/archived"
tar -xzf "$ev/results/raw-logs.tar.gz" -C "$out/archived" -- published-observations
python3 - "$out/archived/published-observations" "$out/published-observations" <<'PYCOMPARE'
from pathlib import Path
import re
import sys
def contents(root):
    return {p.name:re.sub(r"(?m)^ACCEPT source=\S+ ", "ACCEPT ", p.read_text()) for p in Path(root).iterdir()}
assert contents(sys.argv[1])==contents(sys.argv[2])
print("Matched all archived published-history observation logs.")
PYCOMPARE
for mode in normal san; do
    args=()
    if test "$mode" = san; then args=(--san); fi
    dest="$out/runtime-$mode"
    python3 -B "$ev/tools/verify.py" "$base" "$ev" head "$ev/tools/trace.c" "$dest" "${args[@]}"
    gzip -dc "$ev/results/runtime-$mode.json.gz" >"$dest/archived.json"
    python3 -B "$ev/tools/compare.py" "$dest/archived.json" "$dest/matrix.json"
done
