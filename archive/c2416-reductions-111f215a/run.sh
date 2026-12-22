#!/bin/bash
# usage: run.sh newlangc files...
N=$1; shift
for f in "$@"; do b=/tmp/ev/out/$(basename $f .nl); mkdir -p /tmp/ev/out
$N --check $f >$b.chk 2>&1; c=$?; e=-; n0=-; n2=-
if [ $c = 0 ]; then $N $f >$b.c 2>$b.emit; e=$?; if [ $e = 0 ]; then for O in 0 2; do gcc -std=c17 -Wall -Wextra -Werror -pedantic -O$O $b.c -o $b.x$O && $b.x$O; eval n$O=$?; done; fi; fi
printf '%-34s check=%s c17=%s n0=%s n2=%s %s\n' $(basename $f) $c $e $n0 $n2 "$(cat $b.chk $b.emit 2>/dev/null | grep -m1 error | sed 's/.*error//' | cut -c1-150)"; done
