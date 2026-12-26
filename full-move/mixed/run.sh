#!/bin/bash
# apart: each generated file is its own object. one: each library, with its extern file, is one object.
cd "$(dirname "$0")"; N=$1; H=$PWD; L=$H/../literal
for mode in check assume; do W=$(mktemp -d)
e() { $N --contracts=$mode --emit-c-library $W/$1 $2 ${3:+--c-header $3} || exit 1; }
e lit $L/literal.nl $L/mem.h; e sp $L/spans.nl; e down down.nl $H/sheet_down.h; e up up.nl $H/sheet_up.h
[ $mode = check ] && wc -l $W/*.c | sed "s#$W/##"
for l in lit down up; do printf '#include "%s.c"\n#include "%s_extern.c"\n' $l $l > $W/one_$l.c; done
for cc in gcc-14 clang; do for how in apart one; do
 [ $how = apart ] && f="$W/lit.c $W/lit_extern.c $W/down.c $W/down_extern.c $W/up.c $W/up_extern.c" || f="$W/one_lit.c $W/one_down.c $W/one_up.c"
 for o in "-O3" "-O1 -g -fsanitize=address,undefined"; do [ $how = one ] && [ "$o" != -O3 ] && continue
 $cc -std=gnu17 $o -I$W -I$L -I$H $L/orig.c test.c $f $W/sp.c -o $W/t 2>$W/err || { echo "$mode $cc $how $o BUILD"; grep error $W/err | head -4; continue; }
 echo "$mode $cc $how ${o:0:3}: $($W/t 2>&1 | tail -1)"; done; done
# Against C of the same shape.
$cc -std=gnu17 -O3 -I$W -I$L -I$H twopass.c test.c $W/one_lit.c $W/one_down.c $W/one_up.c $W/sp.c -o $W/t2 && echo "$mode $cc one, C of the same shape: $($W/t2 | tail -1)"; done
[ $mode = check ] && { $W/t c; $W/t pank 2>&1 | tail -2; echo "exit ${PIPESTATUS[0]}"; }; rm -rf $W; done
