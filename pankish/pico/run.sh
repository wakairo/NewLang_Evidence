#!/bin/bash
# run.sh NEWLANGC PICOTEST: the tests of upstream and compare.c of full-move/pico, on p3.nl
# (the entry from C is that of P2). PICOTEST is the folder of h2o/picotest at 70b9797.
cd "$(dirname "$0")"; H=$PWD; P=$(cd ../../full-move/pico && pwd); N=$1; T=$2; W=$(mktemp -d)
one() { m=$1 cc=$2 o=$3; D=$(mktemp -d -p $W); F="-std=gnu17 $o -w -I$W/$m -I$D -I$P -I$P/upstream"
 mkdir $D/picotest; cp $T/picotest.[ch] $D/picotest; cp $P/upstream/test.c $D
 $cc $F $D/test.c $D/picotest/picotest.c $W/$m/lib.c -o $D/u && $D/u > $D/o 2>&1; e=$?
 r="p3 $m $cc ${o:0:3}: upstream exit $e, $(grep -c '^ok' $D/o) ok, $(grep -c 'not ok' $D/o) not ok"
 $cc $F $P/compare.c $P/original.c $W/$m/lib.c -o $D/c && r="$r
$($D/c 2>&1 | tail -4)"; echo "$r"; }
for m in check assume; do mkdir $W/$m; $N --contracts=$m --emit-c-library $W/$m/pank p3.nl --c-header $P/phr_out.h || exit 1
printf '#include "%s/entry_p2.c"\n#include "pank.c"\n#include "pank_extern.c"\n' $P > $W/$m/lib.c; done
for m in check assume; do for cc in gcc-14 clang; do for o in "-O1 -g -fsanitize=address,undefined" -O3; do one $m $cc "$o" & done; wait; done; done
rm -rf $W
