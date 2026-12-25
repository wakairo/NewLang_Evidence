#!/bin/bash
# measure_c.sh C_DIR   Cの道具が何を言うか。one = 同じファイル、split = 別のファイル
cd "$1"; t=$(mktemp -d)
tags() { grep -E 'warning:' | grep -oE '\[(-W[a-z0-9=<>-]+|[a-z]+\.[A-Za-z.]+)\]' | sort -u | tr -d '\n'; }
for k in ok call_too_long call_past_end call_escape none_missing one_unchecked tail_off_by_one block_too_early no_reduction; do
  for w in one split; do
    [ $w = one ] && f="$k.one.c" || f="$k.lib.c $k.use.c"
    p=$(for x in $f; do gcc-14 -std=c17 -O2 -Wall -Wextra -c $x -o $t/o 2>&1; done | tags)
    a=$(for x in $f; do for o in -O0 -O1 -O2; do gcc-14 -std=c17 $o -Wall -Wextra -fanalyzer -c $x -o $t/o 2>&1; done; clang --analyze -std=c17 $x -o $t/p 2>&1; done | tags)
    gcc-14 -std=c17 -O0 -g -fsanitize=address,undefined $f -o $t/x 2>/dev/null; timeout 10 $t/x >$t/out 2>&1; r=$?
    s=$(grep -m1 -oE 'AddressSanitizer: [a-z-]+|runtime error: .{0,60}' $t/out)
    gcc-14 -std=c17 -O2 $f -o $t/y 2>/dev/null; timeout 10 $t/y >/dev/null 2>&1; r2=$?
    printf '%s\t%s\t%s\t%s\t%s %s\t%s\n' $k $w "${p:--}" "${a:--}" $r "$s" $r2
  done
done
rm -r $t
