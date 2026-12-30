#!/bin/bash
set -euo pipefail
ev=$(cd -- "$(dirname "$0")/.." && pwd)
built=$(cd -- "${1:?Pass verified builds}" && pwd)
out=${2:?Pass new output directory}
mkdir "$out"
(cd "$ev" && sha256sum -c INPUTS.sha256 && sha256sum -c MANIFEST.sha256)
export LC_ALL=C
ulimit -c 0
base="$built/build-head/newlangc"
python3 -B "$ev/tools/run-observations.py" "$base" "$built/build-observed/newlangc" "$ev/inputs" "$out/measured"
python3 -B "$ev/tools/verify-authorization.py" "$out/measured" >"$out/authorization.tsv"
for n in observations omissions; do cmp "$ev/results/$n.tsv" "$out/measured/$n.tsv"; done
cmp "$ev/results/authorization.tsv" "$out/authorization.tsv"
bash "$ev/tools/build-reader.sh" "$built/sources/head" "$built/build-head" "$ev/tools/observe.c" "$out/reader"
python3 -B "$ev/tools/observe-all.py" "$out/reader" "$ev" "$out/published-observations"
mkdir "$out/archived"
tar -xzf "$ev/results/raw-logs.tar.gz" -C "$out/archived" -- published-observations
python3 - "$out/archived/published-observations" "$out/published-observations" <<'PYCOMPARE'
from pathlib import Path
import re
import sys
def contents(root):
    return {p.name:re.sub(r'(?m)^ACCEPT source=\S+ ', 'ACCEPT ', p.read_text()) for p in Path(root).iterdir()}
assert contents(sys.argv[1])==contents(sys.argv[2])
print('Matched all archived published-history observation logs.')
PYCOMPARE
for group in original supplemental; do
    source="$ev"
    if test "$group" = supplemental; then source="$ev/runtime-cases"; fi
    for mode in normal san; do
        opts=()
        if test "$mode" = san; then opts=(--san); fi
        dst="$out/runtime-$group-$mode"
        python3 -B "$ev/tools/verify.py" "$base" "$source" head "$ev/tools/trace.c" "$dst" "${opts[@]}"
        gzip -dc "$ev/results/runtime-$group-$mode.json.gz" >"$dst/archived.json"
        python3 -B "$ev/tools/compare.py" "$dst/archived.json" "$dst/matrix.json"
    done
done
