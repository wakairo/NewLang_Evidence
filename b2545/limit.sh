#!/bin/sh
# limit.sh SRC COUNT: what a smaller limit does to each entry of linear_facts.c, on random fact lists.
# Builds one copy of SRC/linear_facts.c for each limit; nothing of the compiler is changed.
set -e
here=$(cd "$(dirname "$0")" && pwd); d=$(mktemp -d); cp "$1/linear_facts.h" "$d/"
for n in 256 20000 2000000; do
  sed "s/MAX_COMBINATIONS = 20000/MAX_COMBINATIONS = $n/" "$1/linear_facts.c" > "$d/f$n.c"
  # the count of the last search, to tell a decided answer from one that met the limit
  sed -i "s/^bool nl_linear_proves/size_t nl_linear_count;\n&/; s/    return proves(&search, goal);/    const bool r = proves(\&search, goal); nl_linear_count = search.combinations; return r;/; s/    return contradicts(&search);/    const bool r = contradicts(\&search); nl_linear_count = search.combinations; return r;/" "$d/f$n.c"
  gcc-14 -O2 -Dnl_linear_proves=p$n -Dnl_linear_agreed=a$n -Dnl_linear_contradicts=c$n -Dnl_linear_same=s$n -Dnl_linear_add=d$n -Dnl_linear_count=n$n -c "$d/f$n.c" -o "$d/f$n.o"
done
gcc-14 -O2 -I "$d" "$here/limit.c" "$d"/f*.o -o "$d/limit"; "$d/limit" "$2"; rm -r "$d"
