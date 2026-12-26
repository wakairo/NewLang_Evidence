#!/bin/bash
# 使い方: tree.sh 試作のnewlangc zlib-1.3.2のソース 直した後のmbsalign.c p2531/swap 作業場所
set -e; nl=$1 z=$2 m=$3 s=$4 W=$5; rm -rf "$W"; mkdir -p "$W"/{uc,up}/lib; cp -r "$z" "$W/zc"; cp -r "$z" "$W/zp"
(cd "$W/zc" && ./configure --static >/dev/null); cd "$W/zp"; ./configure --static >/dev/null; python3 "$s/zlib.py" .
"$nl" --emit-c-library table "$s/z12/table.nl" --c-header stdio.h; cp "$s/z24/gz_pank.h" .; "$nl" --emit-c-library load "$s/z24/load.nl" --c-header gz_pank.h
cp "$m" "$W/uc/lib/mbsalign.c"; cp "$m" "$W/up/lib/mbsalign.c"; python3 "$s/269/product.py" "$W/up"; cp "$s/269/mbs_pank.h" "$W/up/lib"
cd "$W/up/lib"; "$nl" --emit-c-library mbs "$s/269/mbs.nl" --c-header mbs_pank.h
