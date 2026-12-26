#!/bin/bash
# The upstream hexdump tests: original C, prototypes, original C again.
cd /home/user/w; f=text-utils/hexdump-parse.c; cp ul87/$f /tmp/rt-keep.c
for v in fixed pank_a pank_b pank_a_share bad fixed; do cp /home/user/rt/src/$v.c ul87/$f
 for k in b s; do ninja -j3 -C ul87-$k hexdump >/tmp/rt.bld 2>&1 || { echo "$v $k BUILD FAIL"; grep error /tmp/rt.bld | head -5; continue; }
  w=$(grep -c warning: /tmp/rt.bld)
  for t in highlighting format-strings; do for l in 0; do
   rm -rf ul87-$k/tests/diff/hexdump; out=$(cd ul87 && ASAN_OPTIONS=detect_leaks=$l bash tests/ts/hexdump/$t --srcdir=$PWD --builddir=$W/ul87-$k 2>&1)
   echo "$v $k $t warnings=$w | $(echo "$out" | grep -cE '\.\.\. OK|: OK| OK') OK, $(echo "$out" | grep -c FAILED) FAILED | $(cat ul87-$k/tests/diff/hexdump/* 2>/dev/null | grep -hoE 'AddressSanitizer: [a-zA-Z-]+|LeakSanitizer: detected|double free detected' | sort | uniq -c | tr '\n' ';')"; done; done; done; done
cp /tmp/rt-keep.c ul87/$f
