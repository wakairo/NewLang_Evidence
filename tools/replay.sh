#!/bin/bash
set -euo pipefail
ev=$(cd -- "$(dirname "$0")/.." && pwd)
built=$(cd -- "${1:?Pass verified builds}" && pwd)
out=${2:?Pass new output directory}
mkdir "$out"
(cd "$ev" && sha256sum -c INPUTS.sha256 && sha256sum -c MANIFEST.sha256)
export LC_ALL=C
ulimit -c 0
main="$built/build-main/newlangc"
obs="$built/build-observed/newlangc"
python3 -B "$ev/tools/measure.py" "$main" "$obs" "$ev/groups" "$out/obs"
cmp "$ev/results/observations.tsv" "$out/obs/observations.tsv"
cmp "$ev/results/controls.tsv" "$out/obs/controls.tsv"
echo 'Matched the publication and record-control tables.'
for mode in normal san; do
    opts=()
    if test "$mode" = san; then opts=(--san); fi
    dst="$out/$mode"
    python3 -B "$ev/tools/verify.py" "$main" "$ev/groups" head "$ev/tools/trace.c" "$dst" "${opts[@]}"
    gzip -dc "$ev/results/$mode.json.gz" >"$dst/archived.json"
    python3 -B "$ev/tools/compare.py" "$dst/archived.json" "$dst/matrix.json"
done
mkdir "$out/history"
bash "$ev/tools/build-reader.sh" "$built/sources/main" "$built/build-main" "$ev/tools/observe.c" "$out/history/reader"
for n in edge-same-numeric-id owner-entry-mixed-true owner-entry-mixed-false same-owner-true; do
    "$out/history/reader" "$ev/groups/inputs/$n.nl" >"$out/history/$n.stdout" 2>"$out/history/$n.stderr"
done
"$out/history/reader" --independent "$ev/groups/inputs/edge-same-numeric-id.nl" >"$out/history/separate.stdout" 2>"$out/history/separate.stderr"
mkdir "$out/archive"
tar -xzf "$ev/results/raw-logs.tar.gz" -C "$out/archive" baseline/history
python3 - "$out/archive/baseline/history" "$out/history" <<'PYCOMPARE'
from pathlib import Path
import re
import sys

def records(directory):
    return {p.name:re.sub(r'(?m)^ACCEPT source=\S+ ', 'ACCEPT ', p.read_text())
            for p in Path(directory).iterdir() if p.suffix in ('.stdout','.stderr')}
assert records(sys.argv[1])==records(sys.argv[2])
print('Matched both ordinary and crossed published-history observations.')
PYCOMPARE
python3 -B "$ev/tools/probe-frames.py" "$ev/groups/inputs/N2-typed-true.nl" "$out/frame-inputs"
diff -r "$ev/extra" "$out/frame-inputs"
python3 -B "$ev/tools/check-frames.py" "$main" "$obs" "$out/frame-inputs" "$out/frame-replay" >"$out/frame-results.tsv"
cmp "$ev/results/frame-results.tsv" "$out/frame-results.tsv"
