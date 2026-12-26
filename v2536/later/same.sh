#!/bin/bash
# 使い方: same.sh newlangc 。通る版は上流のCと比べ、断られるはずの版は診断を出す
cd "$(dirname "$0")"; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; : >"$T/all.h"
for f in nl/*.nl; do v=$(basename $f .nl); sed -E "s/^export\(c\) fn ([a-z0-9_]+)/export(c) fn ${v}_\1/" $f >"$T/$v.nl"
 if m=$("$1" --emit-c-library "$T/$v" "$T/$v.nl" 2>&1); then echo "$v 通る"; echo "#include \"$v.h\"" >>"$T/all.h"; else echo "$v 断る: ${m##*/}"; rm -f "$T/$v.c"; fi; done
${CC:-gcc-14} -std=gnu17 -O1 -g -fsanitize=address,undefined -I"$T" same.c "$T"/l*.c -o "$T/a" && "$T/a"
