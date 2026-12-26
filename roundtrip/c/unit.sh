#!/bin/bash
# unit.sh NEWLANGC : every version that compiles, plain and sanitized, gcc and clang
cd "$(dirname "$0")/.."; U=${U:-/home/user/w/ul87}
t() { n=$1; h=$2; shift 2; python3 nl/bind.py $N nl/$n.nl gen/$n.c || return
 for cc in gcc-14 clang; do for f in "-O2" "-O1 -g -fsanitize=address,undefined"; do
  $cc -std=gnu17 $f -Wall -Wextra -Werror -Wno-unused-function -Ic -I$U/include -I$U/text-utils -include /home/user/w/ul87-b/config.h -DCORE="\"../gen/$n.c\"" -DSHIM="\"$h\"" -DSPAN=pk_${n}_read_span_type_6 "$@" c/test_fail.c -o /tmp/rt.bin 2>/tmp/rt.err || { echo "$n $cc $f: BUILD"; head -5 /tmp/rt.err; continue; }
  out=$(/tmp/rt.bin 2>&1); echo "$n $* $cc ${f:0:3}: exit $? $(echo "$out" | grep -E -m1 'ERROR|runtime error|Assert|free\(\)|^ok|SUMMARY')"; done; done; }
N=$1
t a_ok shim_a.h; t a_ok_named shim_a.h -DNAMED; t b_ok shim_b.h; t d_ok shim_b.h -DONE_CALL; t d_ok shim_b.h -DONE_CALL -DFORGET
t a_bad_share shim_a.h -DNO_TEXT; t a_bad_swap shim_a.h; t b_bad_swap shim_b.h
