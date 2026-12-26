#!/bin/bash
# run.sh NEWLANGC FORM...   FORM is literal, one or spans: FORM.nl with entry_FORM.c.
cd "$(dirname "$0")"; H=$PWD; N=$1; shift
for f; do for strict in "" 1; do for mode in check assume; do W=$(mktemp -d); mkdir $W/test
D=${strict:+-DJSMN_STRICT=1}; name="$f${strict:+ strict} $mode"
sed "s/^fn strict() -> bool { false }/fn strict() -> bool { ${strict:+true}${strict:-false} }/; s/true1/true/" $f.nl > $W/p.nl
h=; [ -f mem_$f.h ] && h="--c-header $H/mem_$f.h"
$N --contracts=$mode --emit-c-library $W/pank $W/p.nl $h || exit 1
echo "#include \"$H/entry_$f.c\"" > $W/lib.c; echo '#include "pank.c"' >> $W/lib.c; [ "$h" ] && echo '#include "pank_extern.c"' >> $W/lib.c
{ echo '#define JSMN_HEADER'; echo "#include \"$H/orig.h\""; } > $W/jsmn.h; cp upstream/* $W/test
for cc in gcc-14 clang; do
 B="-std=gnu17 $D -I$W -I$H"
 for o in "-O1 -g -fsanitize=address,undefined" -O3; do
 $cc $B $o $W/test/tests.c $W/lib.c -o $W/u 2>$W/err || { echo "$name $cc BUILD"; grep error $W/err | head; continue; }
 echo "$name $cc ${o:0:3}: upstream $($W/u 2>&1 | tr '\n' ' ')"
 $cc $B $o compare.c $W/lib.c -o $W/c 2>$W/err || { grep error $W/err | head; continue; }
 [ "$o" = -O3 ] && $W/c || $W/c x; done; done 2>&1
rm -rf $W; done; done; done
