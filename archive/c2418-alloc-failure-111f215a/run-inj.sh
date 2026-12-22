#!/bin/bash
# usage: run-inj.sh generated.c   (malloc/free wrapped at link time; MASK bit i fails attempt i)
b=$(basename $1 .c)
gcc -std=c17 -Wall -Wextra -Werror -pedantic -O2 $1 wrap.c -Wl,--wrap=malloc,--wrap=free -o $b.x
gcc -std=c17 -fsanitize=address,undefined -g $1 wrap.c -Wl,--wrap=malloc,--wrap=free -o $b.s
for m in 0 1 2 3; do printf '%s mask=%d ' $b $m; MASK=$m ./$b.x 2>&1 | tr '\n' ' '; MASK=$m ./$b.x 2>/dev/null; r=$?; MASK=$m ./$b.s >/dev/null 2>san; q=$?; echo "rc=$r san_rc=$q san_reports=$(grep -c 'runtime error\|Sanitizer' san)"; done
