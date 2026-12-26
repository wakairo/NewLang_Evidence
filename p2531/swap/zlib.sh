#!/bin/sh
# usage: zlib.sh COMPILER ZLIB-GIT WORK     the upstream tests, crc32.h written again, and the ends of read()
set -e
here=$(cd "$(dirname "$0")" && pwd); nl=$1; z=$2; work=$3; mkdir -p "$work"
for v in c pank; do for k in plain san; do for cc in gcc-14 clang; do
  d="$work/$v-$k-$cc"; rm -rf "$d"; mkdir "$d"; git -C "$z" archive v1.3.2 | tar x -C "$d"; cd "$d"
  F="-O2 -Wall -Wextra"; [ $k = plain ] || F="-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=undefined"
  if [ $v = pank ]; then
    said=$(python3 "$here/zlib.py" .)
    "$nl" --emit-c-library table "$here/z12/table.nl" --c-header stdio.h
    "$nl" --emit-c-library load "$here/z24/load.nl" --c-header gz_pank.h
    cp "$here/z24/gz_pank.h" .
    sed -i 's/ gzread\.o/ gzread.o load.o load_extern.o/' Makefile.in
  fi
  CC=$cc CFLAGS="-Wall -Wextra" ./configure --static >configure.out
  sed -i "s/^CFLAGS=/CFLAGS=$F /" Makefile
  make -j4 all >make.out 2>&1 || { grep -m5 error make.out; exit 1; }
  t=$(make teststatic 2>&1 | grep -cE 'zlib test OK' || true)
  [ $v = c ] && more= || more="table.c table_extern.c"
  mkdir g; $cc $F -DMAKECRCH -I. crc32.c $more -o g/makecrc; (cd g && ./makecrc); cmp g/crc32.h crc32.h && crc=same || crc=DIFFERENT
  $cc $F -I. "$here/z24/ends.c" libz.a -o ends; ends=$(./ends 2>&1 | md5sum | cut -c1-8)
  echo "$v $k $cc: upstream test $t, crc32.h $crc, ends of read() $ends, warnings $(grep -c 'warning:' make.out || true)"
done; done; done
echo "$said"
