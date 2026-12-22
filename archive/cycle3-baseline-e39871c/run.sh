#!/bin/bash
N=$1; shift; O=${OUT:-/tmp/ev/out}; mkdir -p $O
for f in "$@"; do b=$O/$(basename $f .nl)
$N --check $f >$b.chk 2>&1; c=$?; e=-; n0=-; n2=-
if [ $c = 0 ]; then $N $f >$b.c 2>$b.emit; e=$?; if [ $e = 0 ]; then for O_ in 0 2; do gcc -std=c17 -Wall -Wextra -Werror -pedantic -O$O_ $b.c -o $b.x$O_ && $b.x$O_; eval n$O_=$?; done; fi; fi
printf '%-34s check=%s c17=%s n0=%s n2=%s %s\n' $(basename $f) $c $e $n0 $n2 "$(cat $b.chk $b.emit 2>/dev/null | grep -m1 error | sed 's/.*error//' | cut -c1-150)"; done
