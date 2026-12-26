#!/bin/bash
# C0 と、全部の出力を比べる。C0 には、同じ上流の変更をそのまま当てておく。
#   four.sh NEWLANGC DIR [SEED] [COUNT] [LONG]              4つの版（DIR の c0、c1、p1、p2）
#   four.sh NEWLANGC c1|p2 C0DIR VDIR [SEED] [COUNT] [LONG]  1つの版だけ。ほかの版は読まない
# ヘッダは、いつも C0 の物だけを使う（版の場所にヘッダがあっても読まない）。
set -eu -o pipefail; here=$(cd "$(dirname "$0")" && pwd); N=$1; shift; W=$(mktemp -d)
case $1 in c1|p1|p2) VS=$1; C0=$2; V=$3; shift 3;; *) VS="c1 p1 p2"; C0=$1/c0; V=; D=$1; shift;; esac
seed=${1:-2559}; count=${2:-100000}; long=${3:-200}
names="phr_parse_request phr_parse_response phr_parse_headers phr_decode_chunked phr_decode_chunked_is_in_data"
as() { for f in $names; do printf -- '-D%s=%s%s ' $f $1 $f; done; }
# 写しを、ヘッダが1つしか無い所で組み立てる。"..." の include は、同じ場所の物を先に読むため
mkdir "$W/src"; cp "$C0/picohttpparser.h" "$here/four.c" "$W/src"; cp "$C0/picohttpparser.c" "$W/src/c0.c"; list="X(c0_)"
for v in $VS; do list="$list X(${v}_)"; mkdir "$W/src/$v"; cp "${V:-$D/$v}"/* "$W/src/$v"; rm -f "$W/src/$v/picohttpparser.h"; done
more=; grep -q _total_overhead "$W/src/picohttpparser.h" && more=-DHAS_TOTALS
for m in ${CONTRACTS:-check assume}; do
for v in $VS; do [ $v = c1 ] && continue
  mkdir -p "$W/$m/$v"; "$N" --contracts=$m --emit-c-library "$W/$m/$v/pank" "$W/src/$v/$v.nl" --c-header "$W/src/$v/phr_out.h"
  printf '#include "%s/entry_%s.c"\n#include "pank.c"\n#include "pank_extern.c"\n' "$W/src/$v" $v > "$W/$m/$v/lib.c"
done
for cc in ${CCS:-gcc-14 clang-18}; do for o in "-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all" "-O3" "-O3 -funsigned-char"; do
  echo 'int main(void){return 0;}' > "$W/e.c"; $cc $o "$W/e.c" -o "$W/e" 2> /dev/null || { echo "$m $cc ${o:0:20}: 組み立ての部品が無い"; continue; }
  F="-std=gnu17 $o -w -I$W/src"; $cc $F $(as c0_) -c "$W/src/c0.c" -o "$W/c0.o"; O="$W/c0.o"
  for v in $VS; do
    if [ $v = c1 ]; then $cc $F $(as c1_) -c "$W/src/c1/picohttpparser.c" -o "$W/c1.o"; else $cc $F $(as ${v}_) -I"$W/$m/$v" -I"$W/src/$v" -c "$W/$m/$v/lib.c" -o "$W/$v.o"; fi; O="$O $W/$v.o"
  done
  $cc $F $more "-DVERSIONS=$list" "$W/src/four.c" $O -o "$W/four"
  R=0; T=$(PROGRESS="$W/progress" "$W/four" $seed $count $long 2>&1) || R=$?; echo "$m $cc $o: $(tail -30 <<< "$T")"; [ $R = 0 ] || { echo "止まった所：$(cat "$W/progress")"; exit 1; }
  if [ -n "$more" ]; then for v in $VS; do # Track B の、割合の境目に近い長い本文
    $cc $F "-Dc1_phr_decode_chunked=${v}_phr_decode_chunked" "$here/long.c" "$W/c0.o" "$W/$v.o" -o "$W/long"; echo "  long.c $v: $("$W/long")"; done; fi
done; done; [ "$VS" = c1 ] && break; done; rm -rf "$W"
