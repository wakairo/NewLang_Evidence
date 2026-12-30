#!/bin/bash
set -euo pipefail
ev=$(cd -- "$(dirname "$0")/.." && pwd)
built=$(cd -- "${1:?Pass verified builds}" && pwd)
out=${2:?Pass a new output directory}
mkdir "$out"
(cd "$ev" && sha256sum -c INPUTS.sha256 && sha256sum -c MANIFEST.sha256)
export LC_ALL=C
ulimit -c 0
mkdir "$out/prior-cases"
ln -s "$ev/groups/inputs" "$out/prior-cases/inputs"
cp "$ev/previous-oracle.json" "$out/prior-cases/oracle.json"
for area in groups extras; do
    mkdir "$out/$area"
    for run in base prior head san; do
        rev=$run
        side=$run
        source="$ev/$area"
        flags=()
        case "$run" in
            prior)
                if test "$area" = groups; then side=head; source="$out/prior-cases"; else side=base; fi
                ;;
            san) rev=head; side=head; flags=(--san) ;;
        esac
        target="$out/$area/$run"
        python3 -B "$ev/tools/verify.py" "$built/build-$rev/newlangc" "$source" "$side" "$ev/tools/trace.c" "$target" "${flags[@]}"
        gzip -dc "$ev/results/$area-$run.json.gz" >"$target/archived.json"
        python3 -B "$ev/tools/compare.py" "$target/archived.json" "$target/matrix.json"
    done
done
for rev in base prior head; do
    python3 -B "$built/sources/$rev/tests/p2557/holding.py" "$built/build-$rev/newlangc" gcc-14 none
done
