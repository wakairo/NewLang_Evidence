#!/bin/bash
cd "$(dirname "$0")"; N=$1; W=$(mktemp -d)
for m in check assume; do
$N --contracts=$m --emit-c-library $W/out_l literal.nl --c-header mem.h && $N --contracts=$m --emit-c-library $W/out_s spans.nl || exit 1
for cc in gcc-14 clang; do for o in "-O3" "-O3 -flto" "-O1 -g -fsanitize=address,undefined"; do
 $cc -std=gnu17 $o -I. -I$W orig.c test.c $W/*.c -o $W/t 2>$W/err && echo "$m $cc $o: $($W/t 2>&1 | tail -1)" || { echo "$m $cc $o: BUILD"; head -3 $W/err; }; done; done; done; rm -rf $W
