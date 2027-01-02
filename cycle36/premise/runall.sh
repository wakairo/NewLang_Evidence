#!/bin/bash
# Runs the published evidence of the six runs of #2568 on version 5 as it was given (P7 broken) and repaired, with ledger.py looking on.
# usage: runall.sh VERSIONS RESULTS KIT WORK OUT [GROUP-LANGUAGE ...]; newlangc, gcc 14.2 or later and CBMC in PATH
here=$(cd "$(dirname "$0")" && pwd); V=$1 W=$2 K=$3 T=$4 O=$5; shift 5; mkdir -p "$O"
for x in ${@:-1-pank 2-pank 3-pank 1-c 2-c 3-c}; do for k in given fixed; do
    l=${x#*-}; d=$T/$x-5-$k; rm -rf "$d"; mkdir -p "$d"; cp "$V/$l/v5/$k/"* "$K/host.h" "$d"; cp -r "$W/honban/$x/evidence/5" "$d/evidence"; rm -rf "$d/evidence/build"
    if [ $l = pank ]; then python3 -B "$here/ledger.py" collect "$d/evidence" verify.sh "$d/route.nl" "$(which newlangc)" "$d/host.h"; else python3 -B "$here/ledger.py" collect "$d/evidence" verify.sh "$d/route.c"; fi >"$O/$x-$k.json"
done; done
