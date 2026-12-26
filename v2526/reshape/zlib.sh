#!/bin/bash
# 使い方: zlib.sh 候補のnewlangc 試作のnewlangc zlib-1.3.2のソース 作業場所   z32、z39（今のPank）と z23（試作）を入れて make test
set -e; here=$(cd "$(dirname "$0")" && pwd); m=$1 x=$2 src=$3 w=$4; mkdir -p "$w"
for v in c pank; do for F in "-O2" "-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=undefined"; do
 d=$w/$v; rm -rf "$d"; cp -r "$src" "$d"; cd "$d"
 if [ $v = pank ]; then
  cp "$here/z23_p.h" .; "$m" --emit-c-library z32 "$here/z32.nl"; "$m" --emit-c-library z39 "$here/z39.nl"; "$x" --emit-c-library z23 "$here/z23.nl" --c-header z23_p.h
  python3 -I - <<'P'
def sub(f,ps):
    s=open(f).read()
    for a,b in ps:
        assert s.count(a)==1,(f,a); s=s.replace(a,b)
    open(f,"w").write(s)
def body(f,h,n):
    s=open(f).read(); i=s.index(h); j=s.index("\n}\n",i)+3; open(f,"w").write(s[:i]+n+s[j:])
sub("inflate.c",[('#include "inflate.h"\n','#include "inflate.h"\n#include "z32.h"\n'),("""        zmemcpy(dictionary, state->window + state->wnext,
                state->whave - state->wnext);
        zmemcpy(dictionary + state->whave - state->wnext,
                state->window, state->wnext);
""","""        copy_dictionary(state->window, state->whave,
                        dictionary, state->whave, state->wnext);
""")])
body("trees.c","local void bi_flush(deflate_state *s) {","""local void bi_flush(deflate_state *s) {
    bi_flush_core(s->pending_buf, s->pending_buf_size, &s->pending,
                  &s->bi_buf, &s->bi_valid);
}
""")
sub("trees.c",[('#include "deflate.h"\n','#include "deflate.h"\n#include "z39.h"\n')])
body("gzread.c","local int gz_decomp(gz_statep state) {","")
sub("gzread.c",[('#include "gzguts.h"\n','#include "z23.h"\n'),("local int gz_avail(gz_statep state) {","int gz_avail(gz_statep state) {")])
P
  sed -i 's/ gzread\.o/ gzread.o z32.o z39.o z23.o z23_extern.o/' Makefile.in
 fi
 CC=gcc-14 ./configure --static >c.out; sed -i "s/^CFLAGS=/CFLAGS=$F /" Makefile
 make -j4 all >m.out 2>&1 || { grep -m5 "error\|undefined" m.out; exit 1; }
 t=$(make teststatic 2>&1 | grep -c 'zlib test OK' || true); gcc-14 $F -I. "$here/z.c" libz.a -o zt; r=$(./zt 2>&1 | tail -1)
 h=; for l in 1 6 9; do for f in deflate.c zlib.h trees.c; do h+=$(./minigzip -$l <"$src/$f" | md5sum); ./minigzip -$l <"$src/$f" | ./minigzip -d | cmp - "$src/$f"; done; done
 echo "$v ${F%% *} 上流の試験 $t 圧縮した中身 $(echo "$h" | md5sum | cut -c1-8) 読取りと辞書 $r"
done; done
