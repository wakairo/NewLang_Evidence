#!/bin/bash
# run.sh compiler file -> first stopping layer
N=$1; f=$2; b=$(basename $f .nl); d=$(mktemp -d)
o=$($N --check $f 2>&1); r=$?
if [ $r != 0 ]; then echo "$b | CHECK$r $(echo "$o"|grep -m1 error|cut -c1-210)"; exit; fi
o=$($N --emit-c17-to $d/o.c $f 2>&1); r=$?
if [ $r != 0 ]; then o2=$($N --emit-c17-to $f $d/o.c 2>&1); r2=$?; [ $r2 = 0 ] || { echo "$b | C17-$r $(echo "$o"|head -1|cut -c1-160)"; exit; }; fi
gcc -std=c17 -O2 -Wall -Wextra -Werror -pedantic $d/o.c -o $d/x 2>$d/e || { echo "$b | GCC $(head -2 $d/e)"; exit; }
timeout 10 $d/x; echo "$b | native exit $?"
