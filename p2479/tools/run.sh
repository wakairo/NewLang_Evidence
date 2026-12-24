#!/bin/bash
# usage: run.sh compiler files...
C=$1; shift
T=$(mktemp -d)
for f in "$@"; do
  o=$($C --check $f 2>&1); r=$?
  if [ $r = 0 ]; then
    if $C --emit-c17-to $T/a.c $f >$T/e 2>&1; then
      if gcc-14 -std=c17 -pedantic-errors -Wall -Wextra -Werror -O2 $T/a.c -o $T/a 2>$T/e; then $T/a; echo "$(basename $f): native rc=$?"; else echo "$(basename $f): CC FAIL"; head -3 $T/e; fi
    else echo "$(basename $f): EMIT $(head -1 $T/e)"; fi; rm -f $T/a.c
  else echo "$(basename $f): $r $(echo "$o"|head -2|tr '\n' ' '|cut -c1-230)"; fi
done
rm -rf $T
