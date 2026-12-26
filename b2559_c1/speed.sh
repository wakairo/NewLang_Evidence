#!/bin/sh
# usage: speed.sh <C0 dir> <out dir> name=file.c ...
c0=$1 out=$2; shift 2; here=$(cd "$(dirname "$0")" && pwd)
for cc in gcc-14 clang; do
  $cc -O3 -w -I"$here" "$here/speed.c" "$c0/picohttpparser.c" -o "$out/s_c0" ; $cc -O3 -msse4.2 -w -I"$here" "$here/speed.c" "$c0/picohttpparser.c" -o "$out/s_c0sse"
  for v in "$@"; do $cc -O3 -w -I"$here" "$here/speed.c" "${v#*=}" -o "$out/s_${v%%=*}"; done
  for r in 1 2 3; do for v in c0 "$@" c0sse; do n=${v%%=*}; "$out/s_$n" "$cc $n"; done; done
done
