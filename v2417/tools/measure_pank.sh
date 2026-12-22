#!/bin/bash
# 使い方: measure_pank.sh NEWLANGC PANK_DIR OUT_DIR  各ソースの到達層と最初の診断を記録する
set -u; N=$1; S=$2; O=$3; mkdir -p "$O"; printf 'file\tcheck\temit\tgcc_O0\tgcc_O2\trun_O0\trun_O2\n' > "$O/summary.tsv"
for f in "$S"/*.nl; do b=$(basename "$f" .nl); r=(- - - - - -)
  timeout 60 "$N" --check "$f" > "$O/$b.check.txt" 2>&1; r[0]=$?
  if [ ${r[0]} = 0 ]; then timeout 60 "$N" --emit-c17-to "$O/$b.c" "$f" > "$O/$b.emit.txt" 2>&1; r[1]=$?; fi
  if [ "${r[1]}" = 0 ]; then i=2; for o in O0 O2; do gcc -std=c17 -$o -Wall -Wextra -Werror "$O/$b.c" -o "$O/$b.$o.exe" > "$O/$b.gcc_$o.txt" 2>&1; r[$i]=$?
    [ ${r[$i]} = 0 ] && { timeout 10 "$O/$b.$o.exe" > "$O/$b.run_$o.txt" 2>&1; r[$((i+2))]=$?; }; i=$((i+1)); done; fi
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$b" "${r[@]}" >> "$O/summary.tsv"
done; cat "$O/summary.tsv"
