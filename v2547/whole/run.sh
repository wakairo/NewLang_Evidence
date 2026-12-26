#!/bin/bash
# 全部Pankの正本5つを、変更の前（before、AFTER=0）と後（after、隠した試験）で動かす。NEWLANGC=main cafbdc70 相当
set -u; here=$(cd "$(dirname "$0")" && pwd); items=$here/../../v2536/plan/bench/items; w=$(mktemp -d)
for v in before after; do for i in ${*:-A B C D E}; do
  rm -rf "$w/$i"; mkdir -p "$w/$i"; cp "$items/test.h" "$w"; cp "$items/$i"/*.[ch] "$w/$i"; cat "$here/$v/$i.nl" "$here/test/$i.nl" > "$w/$i/port.nl"; cp "$here/test/$i.c" "$w/$i/unit.c"
  cd "$w/$i" || exit 1
  "$NEWLANGC" --emit-c-library port port.nl > log 2>&1 || { echo "$v $i 断られた: $(head -3 log)"; continue; }
  t=hidden.c; [ $i = B ] && { t=; sed -i "s#../../../v2536/plan/bench/items/test.h#../test.h#" unit.c; }
  gcc-14 -std=gnu17 -g -O1 -fsanitize=address,undefined -fno-sanitize-recover=all -DAFTER=$([ $v = after ]; echo $((1-$?))) -I. -Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc $t unit.c port.c -o test 2> log || { echo "$v $i 組み立て失敗"; head -20 log; continue; }
  echo "$v $i $(./test 2>&1 | tail -3)"
done; done
