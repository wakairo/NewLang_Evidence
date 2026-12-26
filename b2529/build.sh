#!/bin/bash
# build.sh coreutils-dir cc outdir [extra flags]: build every version of versions.py
set -e
here=$(cd "$(dirname "$0")" && pwd); S=$1; CC=$2; OUT=$3; shift 3
mkdir -p "$OUT"; cd "$S"
python3 -I - "$here" <<'P' > "$OUT/list"
import sys; g={}; exec(open(sys.argv[1]+'/versions.py').read(), g)
for p,vs in g['V'].items():
    for n,(c,l,h) in vs.items(): print(p, n.replace(' ','_'), c, l or '-', h or '-', sep='\t')
P
while IFS=$'\t' read -r p n c l h; do
  F="-std=gnu23 -O3 $*"; D=(); L=
  [ $h = lto ] && F="$F -flto"
  I="-I. -Ilib -Isrc -I$here/var"
  if [ $h = same ]; then D=("-DSAME_UNIT=\"$here/$l\""); elif [ $l != - ]; then $CC $F -I"$here/var" -c "$here/$l" -o "$OUT/$p.$n.lib.o"; L="$OUT/$p.$n.lib.o"; fi
  $CC $F $I "${D[@]}" -c "$here/callers/$p.$c.c" -o "$OUT/$p.$n.o"
  X=; [ $p = wc ] && X="src/libwc_avx512.a src/libwc_avx2.a"
  $CC $F -Wl,--as-needed -o "$OUT/$p.$n" "$OUT/$p.$n.o" $L src/libver.a lib/libcoreutils.a $X
done < "$OUT/list"
rm "$OUT"/*.o
