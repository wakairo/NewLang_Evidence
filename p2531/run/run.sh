#!/bin/sh
# usage: run.sh COMPILER   (example with every form of argument; gcc-14, clang, ASan and UBSan)
set -e; D=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
W="-std=c17 -Wall -Wextra -Wpedantic -Wconversion -Werror -I$T -I$D"
for mode in check assume; do
"$1" --emit-c-library "$T/use" "$D/use.nl" --c-header prod.h --contracts=$mode
for cc in gcc-14 clang; do for o in -O0 -O2 -O3 "-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all"; do
  $cc $W $o -c "$T/use.c" -o "$T/u.o"; $cc $W -Wno-pedantic $o -c "$T/use_extern.c" -o "$T/x.o"
  $cc -D_GNU_SOURCE -std=gnu17 -I$T -I$D $o "$D/host.c" "$D/prod.c" "$T/u.o" "$T/x.o" -o "$T/host"
  printf '%s %s %s: ' $mode $cc "$o"; "$T/host" 2>/dev/null
done; done; done
