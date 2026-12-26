#!/bin/bash
# promises/changes.sh と同じ。違いは、一覧の2つの見出しを両方読むことと、(イ) に1つ足したこと
# 3つの変更を実際に入れて見る。使い方: changes.sh 統合した版のnewlangc p2531/swap 作業場所(tree.sh)
nl=$1 s=$2 W=$3; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; cd "$T"
lists() { sed -n 's/^\/\* \([a-z_0-9]*\)$/\1/p; s/^ \*   \(can call.*\)/  \1/p' "$1"; }
ko() { "$nl" --emit-c-library "$1" "$2" --c-header "$3" >log 2>&1 || { echo "  Pankで断られる: $(grep -m1 error log | sed 's/^.*nl://')"; return 1; }; }
say() { # 名前 元 直した物 ヘッダ
 ko a "$2" "$4"; ko b "$3" "$4" || return; lists a.h >la; lists b.h >lb; if cmp -s la lb; then echo "$1: 一覧は同じ"; else echo "$1: 一覧が変わる"; diff la lb | sed 's/^/  /'; fi; }
echo "## (イ) 宣言済みの関数の呼出しを1か所足す"
sed 's/^    let k = len(table);/&\n    fputc(i32(10), out);/' $s/z12/table.nl >i12.nl; say "z12 fputc" $s/z12/table.nl i12.nl stdio.h
sed 's/^    store(have, u32(0));/&\n    let again = read(gz_fd(state), subspan(buf, usize(0), usize(0)));/' $s/z24/load.nl >i24.nl; say "z24 read" $s/z24/load.nl i24.nl gz_pank.h
sed 's/^            let Char { bytes, cells, printable } = decode(p, state);/            let first = decode(p, state);\n&/' $s/269/mbs.nl >i269.nl; say "269 mbrtowc（届いている入口）" $s/269/mbs.nl i269.nl mbs_pank.h
sed 's/^            if (iscntrl(i32(c))) { continue(at + usize(1), width); } else { unit };/            if (isprint(i32(c))) { unit } else { unit };\n&/' $s/269/mbs.nl >i269b.nl; say "269 isprint（新しく届く入口）" $s/269/mbs.nl i269b.nl mbs_pank.h
sed 's/subspan(s, at, left);\n/&/; s/let used = loan_write(wc) { |w| mbrtowc(w, p, state) };/&\n    let more = loan_write(wc) { |w| mbrtowc(w, subspan(p, usize(1), used), state) };/' $s/269/mbs.nl >i269c.nl; echo "269 mbrtowcに長さを確かめずに渡す:"; ko c i269c.nl mbs_pank.h
# 3つの題材には、ポインタを受け取る関数が初めて届く入口が無い。その形を見るため、入口を1つ足して試す
{ cat $s/269/mbs.nl; echo 'export(c) fn first(nonnull s: span<read,u8>, nonnull state: ref<write,mbstate_t>) -> bool { iscntrl(i32(0)) }'; } >p1.nl
sed 's/^export(c) fn first(.*{ iscntrl(i32(0)) }/export(c) fn first(nonnull s: span<read,u8>, nonnull state: ref<write,mbstate_t>) -> bool { mbs_restart(state); iscntrl(i32(0)) }/' p1.nl >p2.nl; say "足した入口に mbs_restart（初めて届く、ポインタを受け取る関数）" p1.nl p2.nl mbs_pank.h
echo "## (ハ) 引数を変える"
cat >base.h <<'C'
#include "gz_pank.h"
static inline long c_read(int fd, void *to, size_t n) { return read(fd, to, n); }
static inline void gz_note(gz_state *state, int a, int b) { state->err = a - b; }
static inline void gz_words(gz_state *state, uint32_t *to, size_t n) { (void)state; for (size_t i = 0; i < n; ++i) to[i] = 0; }
static inline void gz_raw(gz_state *state, void *to, size_t n) { (void)state; memset(to, 0, n * 4); }
C
cat >base.nl <<'C'
extern(c) type gz_state;
unchecked extern(c) fn c_read(fd: i32, to: span<write,u8>) -> i64;
unchecked extern(c) fn gz_fd(state: ref<read,gz_state>) -> i32;
unchecked extern(c) fn gz_note(state: ref<write,gz_state>, a: i32, b: i32) -> unit;
unchecked extern(c) fn gz_words(state: ref<write,gz_state>, to: span<write,u32>) -> unit;
unchecked extern(c) fn gz_raw(state: ref<write,gz_state>, to: span<write,u32>) -> unit;
export(c) fn use(nonnull state: ref<write,gz_state>, nonnull b: span<write,u8>, nonnull w: span<write,u32>) -> i64 {
    gz_note(state, i32(1), i32(2)); gz_words(state, w); gz_raw(state, w);
    c_read(gz_fd(state), b)
}
C
cat >same.c <<'C'
#include "new.h"
long use(gz_state *state, uint8_t *b, size_t bn, uint32_t *w, size_t wn);
long use(gz_state *state, uint8_t *b, size_t bn, uint32_t *w, size_t wn) {
    gz_note(state, 1, 2); gz_words(state, w, wn); gz_raw(state, w, wn);
    const gz_state *r = state; return c_read(gz_fd(r), b, bn); }
C
cp $W/zp/gz_pank.h .; "$nl" --emit-c-library lib base.nl --c-header new.h || exit 1
v() { # 名前 sed
 sed -E 's/static inline int gz_fd[^\n]*$//' gz_pank.h | sed 's/^#include "gzguts.h"/#include <stdint.h>\n#include <string.h>\n&/' >gz_pank2.h
 { sed 's/gz_pank.h/gz_pank2.h/' base.h; grep 'gz_fd(' gz_pank.h; } | sed -E "$2" >new.h
 p=; for c in gcc-14 clang; do $c -std=gnu17 -I. -I$W/zp -c lib_extern.c -o /dev/null 2>e && p="$p $c:通る" || p="$p $c:止まる"; done
 q=; for f in "-Wall -Wextra" "-Wall -Wextra -Wconversion -Wsign-conversion"; do gcc-14 -std=gnu17 $f -I. -I$W/zp -c same.c -o /dev/null 2>e && { grep -q '^same.c:.*warning:' e && q="$q 警告" || q="$q 何も出ない"; } || q="$q 止まる"; done
 echo "$1 | $p | 整えたC:$q"; }
v "変えない" ''
v "引数を足す" 's/(gz_fd\(const gz_state \*state)/\1, int flags/'
v "引数を減らす" 's/(gz_note\(gz_state \*state, int a), int b\) \{[^}]*/\1) { state->err = a;/'
v "長さを size_t から unsigned へ" 's/(c_read\(int fd, void \*to, )size_t n/\1unsigned n/'
v "fd を int から short へ" 's/c_read\(int fd/c_read(short fd/'
v "fd を int から unsigned へ" 's/c_read\(int fd/c_read(unsigned fd/'
v "fd を int から long へ（広がる）" 's/c_read\(int fd/c_read(long fd/'
v "結果を int から long へ" 's/static inline int gz_fd/static inline long gz_fd/'
v "const を外す" 's/gz_fd\(const /gz_fd(/'
v "指す先を uint32_t から uint16_t へ" 's/uint32_t \*to/uint16_t *to/'
v "指す先を uint32_t から void へ、長さをバイト数へ" 's/uint32_t \*to, size_t n\) \{[^}]*/void *to, size_t n) { (void)state; memset(to, 0, n);/'
v "長さの意味を、要素の数の2倍までに変える" 's/i < n; \+\+i/i < 2 * n; ++i/'
v "同じ型の2つの引数を入れ替える" 's/gz_note\(gz_state \*state, int a, int b\)/gz_note(gz_state *state, int b, int a)/'
echo "## (ロ) 本体を変える：gz_error が state->out も解放するようにした時"
cp -r $W/zp zp; python3 -I - <<'P'
s=open("zp/gzlib.c").read(); a="    /* free previously allocated message and clear */\n"; assert s.count(a)==1
open("zp/gzlib.c","w").write(s.replace(a,"    free(state->out);\n"+a))
P
mkdir -p q; ko q/load $s/z24/load.nl gz_pank.h; cmp -s q/load.c $W/zp/load.c && echo "  生成物は変わらない" || echo "  生成物が変わる"
gcc-14 -std=gnu17 -Wall -Wextra -Izp -c zp/load_extern.c -o /dev/null 2>e && echo "  照合: 通る（警告 $(grep -c warning e)）"; gcc-14 -std=gnu17 -Wall -Wextra -Izp -c zp/gzlib.c -o /dev/null 2>e && echo "  gzlib.c: 通る（警告 $(grep -c warning e)）"
grep -q gz_error $W/zp/load.h && echo "  ヘッダの一覧に gz_error がある" || echo "  ヘッダの一覧に gz_error は無い（薄いCの gz_failed だけ）"
echo "## 本体を読む行数（空行と注釈を除く）"
python3 -I - "$W" <<'P'
import re,sys
W=sys.argv[1]
def body(f,n):
    s=re.sub(r"/\*.*?\*/","",open(f).read(),flags=re.S); m=re.search(r"^[^\n;#]*\b"+n+r"\([^;{]*\)\s*\{",s,re.M); i=s.index("{",m.start()); d=0
    for j in range(i,len(s)):
        d+=(s[j]=="{")-(s[j]=="}")
        if not d: break
    return sum(1 for l in s[m.start():j+1].split("\n") if l.strip())
z=W+"/zp/gz_pank.h"; e=body(W+"/zp/gzlib.c","gz_error")
for n in("gz_fd","gz_start","gz_would_block","gz_at_end"): print(" ",n,body(z,n))
print("  gz_failed",body(z,"gz_failed"),"+ gz_error",e); print("  mbs_restart",body(W+"/up/lib/mbs_pank.h","mbs_restart"))
P
