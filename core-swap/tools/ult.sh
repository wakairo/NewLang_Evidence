#!/bin/bash
# ult.sh NUM SRCFILE TARGET TSDIR/TSTEST : swap, build and run the upstream test, plain and sanitized
n=$1 f=$2 tg=$3 ts=$4; cd /home/user/w
cp ul$n/$f /tmp/keep$n.c
for v in bad fixed pank pankbad pankesc; do [ -f swap/$n/$v.c ] || continue
  cp swap/$n/$v.c ul$n/$f
  for k in b s; do ninja -j2 -C ul$n-$k $tg >/tmp/bld$n$k 2>&1 || { echo "$v $k BUILD FAIL"; grep error /tmp/bld$n$k | head -5; continue; }
    out=$(cd ul$n && ASAN_OPTIONS=detect_leaks=0 UBSAN_OPTIONS=print_stacktrace=1 bash tests/ts/$ts --srcdir=$PWD --builddir=/home/user/w/ul$n-$k 2>&1); echo "$out" > swap/$n/log.$v.$k
    d=$(cat /home/user/w/ul$n-$k/tests/diff/$ts* 2>/dev/null | grep -hoE 'AddressSanitizer: [a-zA-Z-]+|runtime error.*|Segmentation|core dumped|Assertion.*failed|double free.*' | sort -u | head -3 | tr '\n' ';')
    echo "$v $k $(echo "$out" | grep -E 'FAILED|OK|SKIPPED' | tail -1 | xargs) | $(echo "$out" | grep -E 'FAILED' | cut -c1-60 | xargs) | $d"; done; done
cp /tmp/keep$n.c ul$n/$f
