#!/bin/bash
# 命令数を数える（機械の速さに左右されない）。Debug buildを使う。4並列。
for s in e39871c6 151ddf83; do for k in copyplain copy ari; do for n in 800 400 200 100; do echo $s $k $n; done; done; done |
xargs -P 4 -L1 sh -c 'valgrind --tool=callgrind --callgrind-out-file=raw/cg/$0-$1-$2.out b-$0-Debug/newlangc --check in/$1$2.nl >/dev/null 2>&1
printf "%s\t%s\t%s\t%s\n" $0 $1 $2 $(grep -m1 ^summary: raw/cg/$0-$1-$2.out | cut -d" " -f2)' | sort -k1,1r -k2,2 -k3,3n
