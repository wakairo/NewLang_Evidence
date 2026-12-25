#!/bin/bash
# usage: run.sh NEWLANGC CC FIRSTDIR OUTDIR  -- CHECK -> C17 -> strict native O0/O2/ASan+UBSan
N=$1; CC=$2; F=$3; O=$4; mkdir -p "$O"
W="-std=c17 -Wall -Wextra -Wpedantic -Werror"
for f in "$F"/harness/P?.nl "$F"/src/*.nl; do
  id=$(basename "$f" .nl); d="$O/$id"; mkdir -p "$d"
  timeout 120 "$N" --check "$f" >"$d/check.out" 2>"$d/check.err"; c=$?
  r="check=$c"
  if [ $c = 0 ]; then
    timeout 120 "$N" "$f" >"$d/out.c" 2>"$d/emit.err"; e=$?; r="$r emit=$e"
    if [ $e = 0 ]; then
      for m in "O0:-O0" "O2:-O2" "san:-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all"; do
        t=${m%%:*}; $CC $W ${m#*:} "$d/out.c" -o "$d/$t" 2>"$d/$t.cc.err"; b=$?
        if [ $b = 0 ]; then timeout 60 "$d/$t" >"$d/$t.out" 2>"$d/$t.err"; r="$r $t=$?"; else r="$r $t=CCFAIL"; fi
      done
    fi
  fi
  echo "$id $r | $(head -c 300 "$d/check.err" "$d/emit.err" 2>/dev/null | grep -v '^==>' | tr '\n' ' ')"
done | tee "$O/summary.txt"
