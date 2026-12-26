#!/bin/bash
# 使い方: ws_diff.sh newlangc
set -e; h=$(cd "$(dirname "$0")" && pwd); t=$(mktemp -d); cd "$t"; cp "$h/ws_fake.h" ws_p.h
"$1" --emit-c-library ws_core "$h/ws_core.nl" --c-header ws_p.h
sed 's/ws_fake.h/ws_p.h/' "$h/ws_diff.c" >d.c
sed -i '1i #pragma once' ws_p.h
for F in "-O2" "-O1 -fsanitize=address,undefined"; do gcc-14 -std=gnu17 $F -I. d.c ws_core.c ws_core_extern.c -o d; ./d; done
