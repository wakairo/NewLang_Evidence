#!/bin/bash
# run.sh NEWLANGC C_DIR   C_DIR は make_c.py の出力。番号（nl_fn_13 など）はこの候補の出力に合わせてある
h=$(dirname "$(realpath "$0")"); d=$(mktemp -d)
for z in z32 z39; do "$1" "$h/$z.nl" > $d/g.c || exit 1
  { echo '#include <signal.h>'; echo '#include <stdlib.h>'; echo '#include <string.h>'; sed 's/^int main(void)/int unused_main(void)/' $d/g.c; cat "$h/${z}_main.c"; } > $d/m.c
  for cc in gcc-14 clang; do for o in "-O0 -fsanitize=address,undefined" -O2 -O3; do $cc -std=gnu17 -w $o $d/m.c "$2/$z.ok.lib.c" -o $d/x && echo "$cc $o: $($d/x) -> $?"; done; done
done; rm -r $d
