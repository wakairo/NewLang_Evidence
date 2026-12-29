#!/bin/bash
set -euo pipefail
p=$(cd "$(dirname "$0")" && pwd)
trace="$1"
: > "$p/native.tsv"
for name in newlangc-owner-input-production newlangc; do
  for driver in gcc-14 clang; do
    flags=()
    test "$driver" != clang || flags=(-fsanitize=address,undefined -fno-sanitize-recover=all -fno-pie -no-pie)
    out="$p/artifact-$name"
    mkdir -p "$out"
    cp "$p/$name.h" "$out/record.h"
    for opt in -O0 -O2; do
      "$driver" -std=c17 -Wall -Wextra -Werror "${flags[@]}" "$opt" -I "$out" -include "$p/stub.h" "$p/$name.c" "$p/${name}_extern.c" "$p/native.c" "$trace" -Wl,--wrap=malloc,--wrap=calloc,--wrap=free -o "$out/native"
      for case_id in 0 1 2 3 4 allocation-failure; do
        fail=0
        actual_case="$case_id"
        if test "$case_id" = allocation-failure; then
          fail=1
          actual_case=0
        fi
        result=$(P2507_FAIL="$fail" "$out/native" "$actual_case")
        printf '%s\t%s\t%s\t%s\t%s\n' "$name" "$driver" "$opt" "$case_id" "$result" >> "$p/native.tsv"
      done
    done
  done
done
diff -u <(awk -F '\t' '$1=="newlangc-owner-input-production"{sub(/^[^\t]+\t/,""); print}' "$p/native.tsv") <(awk -F '\t' '$1=="newlangc"{sub(/^[^\t]+\t/,""); print}' "$p/native.tsv")
wc -l "$p/native.tsv"
