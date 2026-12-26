#!/bin/bash
# 知られた不具合のうちNULLの4件を、第12回の入口で受けた時に、どこで止まるか。引数: newlangc
N=${1:?newlangc}; D=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
t() { # 番号 呼出し(正しい) 呼出し(NULL)
  "$N" --emit-c-library "$T/n$1" "$D/n$1.nl" >"$T/log" 2>&1 || { echo "$1 断られる: $(head -1 "$T/log")"; return; }
  for k in ok null; do
    e=$2; [ $k = null ] && e=$3
    printf '#include <stdio.h>\n#include "n%s.h"\nint main(void){ uint32_t two=2; (void)two; printf("%%u ", (unsigned)%s); puts("戻った"); return 0; }\n' "$1" "$e" >"$T/m.c"
    gcc-14 -std=c17 -O2 -fsanitize=address,undefined -I"$T" "$T/m.c" "$T/n$1.c" -o "$T/m" 2>"$T/cc" || { echo "$1 $k C17で失敗"; head -5 "$T/cc"; continue; }
    out=$(ASAN_OPTIONS=detect_leaks=0 "$T/m" 2>&1); echo "$1 $k 終了 $?: $(echo "$out" | head -1 | sed "s|$T/||g")"
  done
}
t 35 'value_kind("never")' 'value_kind(NULL)'
t 69 'match_fstype_core("ext4","ext4")' 'match_fstype_core("ext4",NULL)'
t 195 'reply("x")' 'reply(NULL)'
t 245 'peel(&two)' 'peel(NULL)'
