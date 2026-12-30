#!/bin/bash
set -euo pipefail
ev=$(cd -- "$(dirname "$0")/.." && pwd)
built=$(cd -- "${1:?Pass verified builds}" && pwd)
out=${2:?Pass a new output directory}
mkdir "$out"
(cd "$ev" && sha256sum -c INPUTS.sha256 && sha256sum -c MANIFEST.sha256)
export LC_ALL=C
ulimit -c 0
base="$built/build-base/newlangc"
python3 -B "$ev/tools/run-observations.py" "$base" "$built/build-observed/newlangc" "$ev/inputs" "$out/observed"
python3 -B "$ev/tools/verify-authorization.py" "$out/observed" >"$out/authorization.tsv"
for name in observations omissions; do cmp "$ev/results/$name.tsv" "$out/observed/$name.tsv"; done
cmp "$ev/results/authorization.tsv" "$out/authorization.tsv"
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
for group in fixed new; do
    folder=$ev
    if test "$group" = new; then folder="$ev/runtime-cases"; fi
    for mode in normal san; do
        args=()
        if test "$mode" = san; then args=(--san); fi
        dest="$out/runtime-$group-$mode"
        python3 -B "$ev/tools/verify.py" "$base" "$folder" head "$ev/tools/trace.c" "$dest" "${args[@]}"
        gzip -dc "$ev/results/runtime-$group-$mode.json.gz" >"$dest/archived.json"
        python3 -B "$ev/tools/compare.py" "$dest/archived.json" "$dest/matrix.json"
    done
done
