#!/bin/bash
set -euo pipefail
ev=$(cd -- "$(dirname "$0")/.." && pwd)
built=$(cd -- "${1:?Pass a directory containing verified builds}" && pwd)
out=${2:?Pass a new directory for the replays}
mkdir "$out"
(cd "$ev" && sha256sum -c MANIFEST.sha256 && sha256sum -c INPUTS.sha256)
export LC_ALL=C
ulimit -c 0
for phase in measurements followup targeted; do
    group=$phase
    if test "$phase" = measurements; then group=groups; fi
    mkdir "$out/$phase"
    for stage in parent direct integration direct-san integration-san; do
        opts=()
        side=head
        revision=$stage
        case "$stage" in
            parent) side=base ;;
            *-san) revision=${stage%-san}; opts=(--san) ;;
        esac
        target="$out/$phase/$stage"
        python3 -B "$ev/tools/verify.py" "$built/build-$revision/newlangc" "$ev/$group" \
            "$side" "$ev/tools/trace.c" "$target" "${opts[@]}"
        gzip -dc "$ev/results/$phase-$stage.json.gz" >"$target/archived.json"
        python3 -B "$ev/tools/compare.py" "$target/archived.json" "$target/matrix.json"
    done
done
for name in parent direct integration; do
    python3 -B "$built/sources/$name/tests/p2557/holding.py" "$built/build-$name/newlangc" gcc-14 none
done
