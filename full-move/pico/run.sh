#!/bin/bash
# run.sh NEWLANGC PICOTEST [VERSION...]: the tests of upstream and compare.c.
# PICOTEST is the folder of h2o/picotest at 70b9797. A VERSION is p1: p1.nl and entry_p1.c.
cd "$(dirname "$0")"; H=$PWD; N=$1; P=$2; shift 2
for v in ${@:-p1}; do for m in check assume; do W=$(mktemp -d)
$N --contracts=$m --emit-c-library $W/pank $v.nl --c-header $H/phr_out.h || exit 1
printf '#include "%s/entry_%s.c"\n#include "pank.c"\n#include "pank_extern.c"\n' $H $v > $W/lib.c
mkdir $W/picotest; cp $P/picotest.[ch] $W/picotest; cp upstream/test.c upstream/picohttpparser.h $W
for cc in gcc-14 clang; do for o in "-O1 -g -fsanitize=address,undefined" -O3; do
 F="-std=gnu17 $o -w -I$W -I$H -I$H/upstream"
 $cc $F $W/test.c $W/picotest/picotest.c $W/lib.c -o $W/u && $W/u > $W/o 2>&1; e=$?
 echo "$v $m $cc ${o:0:3}: upstream exit $e, $(grep -c '^ok' $W/o) ok, $(grep -c 'not ok' $W/o) not ok"
 $cc $F compare.c original.c $W/lib.c -o $W/c && $W/c 2>&1 | tail -4; done; done; rm -rf $W; done; done
