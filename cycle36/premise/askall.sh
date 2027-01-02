#!/bin/bash
# What ledger.py says of the six runs. usage: askall.sh WORK OUT [why]     (WORK and OUT as for runall.sh: the record is of the files as they lie there)
here=$(cd "$(dirname "$0")" && pwd)
for g in 1-pank 2-pank 3-pank 1-c 2-c 3-c; do for k in given fixed; do
    l=${g#*-}; s=$1/$g-5-$k/route.$([ $l = pank ] && echo nl || echo c)
    echo "$g $([ $k = given ] && echo 渡した版（P7が破れている） || echo 正しく直した版)"; python3 -B "$here/ledger.py" ask "$2/$g-$k.json" "$here/meaning/$g.json" "$s" | if [ "$3" ]; then cat; else grep "^P"; fi | sed 's/^/  /'
done; done
