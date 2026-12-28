#!/bin/bash
# 1つのスタック（16KiB）を、フレームの大きさ、段数、最適化、設定を替えてあふれさせる。壊したバイト数を出す
cd "$(dirname "$0")"; o=$(mktemp -d)
one(){ # cc opt flag linkflag N DEPTH name
  $1 -w $2 $3 -DN=$5 -DDEPTH=$6 -I. -pthread -c frame.c -o $o/$7.f.o && $1 -w $2 $3 -I. -pthread -c guard_probe.c -o $o/$7.g.o && $1 $2 $4 -pthread $o/$7.f.o $o/$7.g.o -o $o/$7 && $o/$7 16384 2>&1 | sed -E 's/SEGV.*guard: /止まった 壊した=/;s/returned.*guard: /戻った 壊した=/'; }
for cc in gcc-13 gcc-14 clang-18; do for opt in -O0 -O2 -O3; do for p in "-fno-stack-clash-protection" "-fstack-clash-protection"; do
  r=""; for nd in "20000 1" "24000 1" "3000 9" "4090 9" "5000 6" "9000 4" "40000 1"; do set -- $nd; r="$r | $1x$2: $(one $cc $opt $p "" $1 $2 $cc$opt$p$1)"; done; echo "$cc $opt $p$r"; done; done; done
echo "== LTO：組み立てる時だけ付け、つなぐ時は切る"
for cc in gcc-14; do for l in "-flto" "-flto -fno-stack-clash-protection"; do echo "$cc link=$l $(one $cc "-O2 -flto" -fstack-clash-protection "$l" 20000 1 lto)"; done; done
echo "== 信号の処理のスタック（ガードなし）"
for cc in gcc-14 clang-18; do $cc -w -O2 -fstack-clash-protection -DN=20000 -I. frame.c altstack.c -o $o/alt && $o/alt; done
rm -rf $o
