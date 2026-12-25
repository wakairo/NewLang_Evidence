#!/bin/bash
# run.sh NEWLANGC name...
N=$1; shift
for f; do timeout 100 $N $f.nl > $f.c 2>$f.err && gcc-14 -std=c17 -O2 -Wall -Wextra -Werror -pedantic-errors -fsanitize=address,undefined $f.c -o $f.x && ./$f.x; echo "$f -> $? $(head -1 $f.err)"; done
