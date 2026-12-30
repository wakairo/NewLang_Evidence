#!/bin/bash
set -euo pipefail
ev=$(cd -- "$(dirname "$0")/.." && pwd)
built=$(cd -- "${1:?Pass a directory containing verified builds}" && pwd)
out=${2:?Pass a new directory for the replays}
mkdir "$out"
(cd "$ev" && sha256sum -c MANIFEST.sha256 && sha256sum -c INPUTS.sha256)
export LC_ALL=C
ulimit -c 0
while read -r phase group parent; do
    mkdir -p "$out/$phase/$group"
    area=groups
    if test "$phase" = followup; then area=followup; fi
    for run in base head san; do
        options=()
        case "$run" in
            base) side=base; compiler=$parent ;;
            head) side=head; compiler=$group ;;
            san)  side=head; compiler=$group; options=(--san) ;;
        esac
        target="$out/$phase/$group/$run"
        python3 -B "$ev/tools/verify.py" "$built/build-$compiler/newlangc" \
          "$ev/$area/$group" "$side" "$ev/tools/trace.c" "$target" "${options[@]}"
        archive="$out/$phase/$group/archived-$run.json"
        gzip -dc "$ev/results/$phase-$group-$run.json.gz" >"$archive"
        python3 -B "$ev/tools/compare.py" "$archive" "$target/matrix.json"
    done
done <<'EOF'
measurements if-owner if-base
measurements formal if-owner
measurements loop formal
measurements integrated base
followup formal if-owner
followup loop formal
followup integrated base
EOF
for group in if-owner formal loop integrated; do
    python3 -B "$built/sources/$group/tests/p2557/holding.py" "$built/build-$group/newlangc" gcc-14 none
done
python3 -B "$ev/tools/original-replay.py" \
    "$out/measurements/integrated/head/ledger-check-accepts-c17-refuses/out.c" \
    "$ev/tools/trace.c" "$out/original-runtime"
mkdir "$out/archive"
tar -xzf "$ev/results/raw-logs.tar.gz" -C "$out/archive" -- original-runtime
for opt in O0 O2; do
    for fail in 0 1 2 3; do
        for kind in stdout stderr exit; do
            cmp "$out/archive/original-runtime/$opt-$fail.$kind" "$out/original-runtime/$opt-$fail.$kind"
        done
    done
done
