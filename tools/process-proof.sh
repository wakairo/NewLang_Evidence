#!/bin/bash
set -euo pipefail
out=$1
built=$2
ev=$3
mkdir -p "$out"
for rev in base head; do
    bash "$ev/tools/build-reader.sh" "$built/sources/$rev" "$built/build-$rev" "$ev/tools/observe.c" "$out/observer-$rev"
    mkdir -p "$out/$rev"
    for p in "$ev"/groups/inputs/*.nl; do
        n=$(basename "$p" .nl)
        "$out/observer-$rev" "$p" >"$out/$rev/$n.stdout" 2>"$out/$rev/$n.stderr"
    done
done
