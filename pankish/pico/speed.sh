#!/bin/bash
# speed.sh NEWLANGC: time of P2 and P3 to the original (no SSE4.2), -O3, contracts=check. Three rounds, turn by turn.
cd "$(dirname "$0")"; P=$(cd ../../full-move/pico && pwd); W=$(mktemp -d)
for v in p2 p3; do mkdir $W/$v; s=$v.nl; [ $v = p2 ] && s=$P/p2.nl
$1 --emit-c-library $W/$v/pank $s --c-header $P/phr_out.h || exit 1
printf '#include "%s/entry_p2.c"\n#include "pank.c"\n#include "pank_extern.c"\n' $P > $W/$v/lib.c
for cc in gcc-14 clang; do $cc -std=gnu17 -O3 -w -I$P -I$P/upstream -I$W/$v $P/speed.c $P/original.c $W/$v/lib.c -o $W/$v$cc; done; done
for k in 1 2 3; do for cc in gcc-14 clang; do for v in p2 p3; do echo "$cc | $v$($W/$v$cc)"; done; done; done | sort; rm -rf $W
