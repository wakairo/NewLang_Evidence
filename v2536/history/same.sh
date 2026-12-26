#!/bin/bash
# 使い方: same.sh newlangc
set -e; cd "$(dirname "$0")"; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; : >"$T/all.h"
for v in z12_1 z12_2 z12_3 c27_2 c27_3 c27_4 c43_3 c13_2 c13_3 c13_4; do f=nl/$v.nl; [ $v = c43_3 ] && f=nl/c43_3.ok.nl
 sed -E "s/^export\(c\) fn [a-z_]+/export(c) fn $v/" $f >"$T/$v.nl"; "$1" --emit-c-library "$T/$v" "$T/$v.nl"; echo "#include \"$v.h\"" >>"$T/all.h"; done
gcc-14 -std=gnu17 -O1 -g -fsanitize=address,undefined -I"$T" same.c "$T"/*_?.c -o "$T/a" && "$T/a"
