#!/bin/sh
# build.sh コンパイラの元 出力。元の linear_facts.c の上限だけを変えられるようにして、静的な関数ごと取り込む。
d=$(mktemp -d); sed -e 's/MAX_COMBINATIONS = 20000/OLD_LIMIT = 20000/' -e 's/== MAX_COMBINATIONS/== MAX_COMBINATIONS_VALUE/' "$1/src/linear_facts.c" > "$d/search.inc"
gcc -O2 -I"$d" -I"$1/src" "$(dirname "$0")/limit.c" -o "$2"; rm -r "$d"
