#!/bin/bash
# step.sh NEWLANGC PICOTEST DIR: DIR has c0/ (with the change of upstream), p2/ and test.c.
# The tests of upstream at that change, and four.c of Track V with C0 and P2 alone.
set -u -o pipefail; here=$(cd "$(dirname "$0")" && pwd); N=$1; P=$2; D=$(cd "$3" && pwd); W=$(mktemp -d); bad=0
names="phr_parse_request phr_parse_response phr_parse_headers phr_decode_chunked phr_decode_chunked_is_in_data"
as() { for f in $names; do printf -- '-D%s=%s%s ' $f $1 $f; done; }
mkdir $W/picotest; cp $P/picotest.[ch] $W/picotest; cp "$D/test.c" $W
for m in check assume; do mkdir -p $W/$m
$N --contracts=$m --emit-c-library $W/$m/pank $D/p2/p2.nl --c-header $D/p2/phr_out.h || exit 1
printf '#include "%s/entry_p2.c"\n#include "pank.c"\n#include "pank_extern.c"\n' $D/p2 > $W/$m/lib.c
for cc in gcc-14 clang; do for o in "-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all" "-O3" "-O3 -funsigned-char"; do
 C0=; case "$cc$o" in clang*sanitize*) C0=-fno-sanitize=pointer-overflow;; esac # C0 adds 0 to NULL
 F="-std=gnu17 $o -w -I$W -I$D/c0 -I$W/$m -I$D/p2"; echo 'int main(void){return 0;}' > $W/e.c; $cc $o $W/e.c -o $W/e 2>/dev/null || { echo "$m $cc ${o:0:20}: no such part"; continue; }
 $cc $F $W/test.c $W/picotest/picotest.c $W/$m/lib.c -o $W/u && $W/u > $W/o 2>&1; e=$?
 $cc $F $C0 $(as c0_) -c $D/c0/picohttpparser.c -o $W/c0.o && $cc $F $(as p2_) -c $W/$m/lib.c -o $W/p2.o && $cc $F "-DVERSIONS=X(c0_) X(p2_)" $here/four.c $W/c0.o $W/p2.o -o $W/four && $W/four 2559 ${COUNT:-100000} > $W/f 2>&1; f=$?
 echo "$m $cc ${o:0:18}: upstream exit $e, $(grep -c '^ok' $W/o) ok $(grep -c 'not ok' $W/o) not ok; four exit $f: $(tail -1 $W/f | cut -c1-230)"; [ $e = 0 ] && [ $f = 0 ] || bad=1
 if grep -q _total_read $D/c0/picohttpparser.h; then $cc $F $here/totals.c $W/c0.o $W/p2.o -o $W/t && $W/t > $W/g 2>&1; g=$?; echo "   totals exit $g: $(tail -1 $W/g)"; [ $g = 0 ] || bad=1; fi
done; done; done; rm -rf $W; exit $bad
