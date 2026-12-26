#!/bin/bash
# four.sh NEWLANGC DIR [SEED] [COUNT]   4つの版を組み立て、four.c を流す。DIR は freeze.sh が作った、版の置き場所（c0、c1、p1、p2）
set -eu -o pipefail; here=$(cd "$(dirname "$0")" && pwd); N=$1; D=$(cd "$2" && pwd); seed=${3:-2559}; count=${4:-200000}; W=$(mktemp -d)
names="phr_parse_request phr_parse_response phr_parse_headers phr_decode_chunked phr_decode_chunked_is_in_data"
as() { for f in $names; do printf -- '-D%s=%s%s ' $f $1 $f; done; }
for m in ${CONTRACTS:-check assume}; do for v in p1 p2; do
  mkdir -p "$W/$m/$v"; "$N" --contracts=$m --emit-c-library "$W/$m/$v/pank" "$D/$v/$v.nl" --c-header "$D/$v/phr_out.h"
  printf '#include "%s/entry_%s.c"\n#include "pank.c"\n#include "pank_extern.c"\n' "$D/$v" $v > "$W/$m/$v/lib.c"
done
for cc in ${CCS:-gcc-14 clang-18}; do for o in "-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all" "-O3" "-O3 -funsigned-char"; do
  echo 'int main(void){return 0;}' > "$W/e.c"; $cc $o "$W/e.c" -o "$W/e" 2> /dev/null || { echo "$m $cc ${o:0:20}: 組み立ての部品が無い"; continue; }
  F="-std=gnu17 $o -w -I$here"; O=
  for v in c0 c1; do $cc $F $(as ${v}_) -c "$D/$v/picohttpparser.c" -o "$W/$v.o"; O="$O $W/$v.o"; done
  for v in p1 p2; do $cc $F $(as ${v}_) -I"$W/$m/$v" -I"$D/$v" -c "$W/$m/$v/lib.c" -o "$W/$v.o"; O="$O $W/$v.o"; done
  $cc $F "$here/four.c" $O -o "$W/four"
  R=0; T=$(PROGRESS="$W/progress" "$W/four" $seed $count 2>&1) || R=$?; echo "$m $cc $o: $(tail -30 <<< "$T")"; [ $R = 0 ] || { echo "止まった所：$(cat "$W/progress")"; exit 1; }
done; done; done; rm -rf "$W"
