#!/bin/bash
set -euo pipefail
ev=$(cd -- "$(dirname "$0")/.." && pwd)
built=$(cd -- "${1:?Pass a directory containing verified builds}" && pwd)
out=${2:?Pass a new directory for the replays}
mkdir "$out"
(cd "$ev" && sha256sum -c MANIFEST.sha256 && sha256sum -c INPUTS.sha256)
LC_ALL=C
export LC_ALL
ulimit -c 0
while read -r group parent; do
    mkdir "$out/$group"
    for run in base head san; do
        options=()
        case "$run" in
            base) side=base; compiler=$parent ;;
            head) side=head; compiler=$group ;;
            san)  side=head; compiler=$group; options=(--san) ;;
        esac
        python3 -B "$ev/tools/verify.py" "$built/build-$compiler/newlangc" \
          "$ev/groups/$group" "$side" "$ev/tools/trace.c" "$out/$group/$run" "${options[@]}"
        gzip -dc "$ev/results/$group-$run.json.gz" >"$out/$group/archived-$run.json"
        python3 -B "$ev/tools/compare.py" "$out/$group/archived-$run.json" "$out/$group/$run/matrix.json"
    done
    python3 -B "$built/sources/$group/tests/p2557/holding.py" "$built/build-$group/newlangc" gcc-14 none
done <<'EOF'
code match
refuse code
loop loop-base
copy copy-base
early copy
