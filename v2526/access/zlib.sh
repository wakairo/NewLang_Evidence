#!/bin/bash
# 使い方: zlib.sh 試作のnewlangc zlib-1.3.2のソース 作業場所   bi_flush と gz_load を差し替えて make test
set -e; here=$(cd "$(dirname "$0")" && pwd); nl=$1; src=$2; w=$3; mkdir -p "$w"
for v in c pank; do for F in "-O2" "-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=undefined"; do
 d=$w/$v; rm -rf "$d"; cp -r "$src" "$d"; cd "$d"
 if [ $v = pank ]; then
  cp "$here"/z39_p.h "$here"/z24_p.h .
  "$nl" --emit-c-library z39 "$here/z39.nl" --c-header z39_p.h; "$nl" --emit-c-library z24 "$here/z24.nl" --c-header z24_p.h
  python3 -I - <<'P'
def cut(s,h):
    i=s.index(h); j=s.index("\n}\n",i)+3; return s[:i]+s[j:]
s=open("trees.c").read(); s=cut(s,"local void bi_flush(deflate_state *s) {"); s=s.replace('#include "deflate.h"','#include "z39.h"',1); open("trees.c","w").write(s)
s=open("gzread.c").read(); s=cut(s,"local int gz_load(gz_statep state,"); s=s.replace('#include "gzguts.h"\n','#include "z24.h"\n',1)
def sub(a,b):
    global s
    assert s.count(a)==1,a; s=s.replace(a,b)
sub("""            if (gz_load(state, state->out, state->size << 1, &(state->x.have))
                    == -1)
                return -1;
""","""            if (gz_load(state, state->out, state->size << 1, &have) == -1)
                return -1;
            state->x.have = have;
""")
sub("local int gz_fetch(gz_statep state) {\n","local int gz_fetch(gz_statep state) {\n    unsigned have = 0;\n")
sub("local int gz_avail(gz_statep state) {\n    unsigned got;\n","local int gz_avail(gz_statep state) {\n    unsigned got = 0;\n")
sub("state->in = (unsigned char *)malloc(state->want);","state->in = (unsigned char *)calloc(1, state->want);")
sub("state->out = (unsigned char *)malloc(state->want << 1);","state->out = (unsigned char *)calloc(2, state->want);")
open("gzread.c","w").write(s)
P
  sed -i 's/ gzread\.o/ gzread.o z39.o z39_extern.o z24.o z24_extern.o/' Makefile.in
 fi
 CC=gcc-14 ./configure --static >c.out; sed -i "s/^CFLAGS=/CFLAGS=$F /" Makefile
 make -j4 all >m.out 2>&1 || { grep -m5 error m.out; exit 1; }
 t=$(make teststatic 2>&1 | grep -c 'zlib test OK' || true)
 h=; for l in 1 6 9; do for f in deflate.c zlib.h trees.c; do h+=$(./minigzip -$l <"$src/$f" | md5sum); ./minigzip -$l <"$src/$f" | ./minigzip -d | cmp - "$src/$f"; done; done
 echo "$v ${F%% *} 上流の試験 $t 圧縮した中身 $(echo "$h" | md5sum | cut -c1-8) bi_flushの呼出し元 $(grep -c 'bi_flush(s)' trees.c)"
done; done
