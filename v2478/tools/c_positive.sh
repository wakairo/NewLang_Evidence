#!/bin/bash
# 正しいC版: 警告なしのbuildと、確保失敗0〜3回目の確保・解放の順。
for v in base ch1 ch2; do for k in direct "list client"; do s=; for x in $k; do s+=" c/$v/$x.c"; done
  for O in O0 O2; do gcc-14 -std=c17 -$O -Wall -Wextra -Wpedantic -Werror $s "${TRACE:?}" -Wl,--wrap=malloc,--wrap=free -o /tmp/c_pos || { echo "$v $k BUILD"; continue; }
    l=; for n in 0 1 2 3; do t=$(P2429_FAIL=$n /tmp/c_pos); l+="$O/$n:$? ${t% }; "; done; echo "c/$v/${k/list client/factored} | native | $l"; done; done; done
