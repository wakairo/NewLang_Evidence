#!/bin/bash
# pank.sh NEWLANGC FILE.nl... : 最初に止まった層、または確保失敗0〜3回目の native の結果を1行ずつ出す。
# TRACE は NewLang_Compiler の tests/p2429/trace.c。
N=$1; shift; T=${TRACE:?}
for f; do b=${f%.nl}; d=$(mktemp -d)
  o=$("$N" --check "$f" 2>&1); r=$?
  if [ $r != 0 ]; then echo "$b | CHECK $r | $(echo "$o" | grep -m1 error | sed "s|^.*\.nl:||" | cut -c1-170)"; rm -r "$d"; continue; fi
  if ! "$N" --emit-c17-to "$d/o.c" "$f" >"$d/l" 2>&1; then echo "$b | C17 | $(head -1 "$d/l" | cut -c1-170)"; rm -r "$d"; continue; fi
  line=
  for O in O0 O2; do
    gcc-14 -std=c17 -$O -Wall -Wextra -Wpedantic -Werror "$d/o.c" "$T" -Wl,--wrap=malloc,--wrap=free -o "$d/x" 2>"$d/e" || { line="GCC $(head -1 "$d/e")"; break; }
    for n in 0 1 2 3; do t=$(P2429_FAIL=$n timeout 10 "$d/x" 2>/dev/null); line+="$O/$n:$? ${t% }; "; done
  done
  echo "$b | native | $line"; rm -r "$d"
done
