# 新しく受理した公開の例（`f(s: span<read,u8>, t: span<read,u8>, n: usize, c: bool) -> usize` の形）を、Cから直に呼んで確かめる
#   python3 newacc.py newlangc 一覧の文書
# gccのASan/UBSanで範囲外と0割り、clangの unsigned-integer-overflow（trap）で桁あふれと引き過ぎを見る（trap は lib.c だけに付ける。試験側の乱数は桁あふれを使う）
import sys,re,subprocess,tempfile,collections
K,L=sys.argv[1:3]; c=collections.Counter()
MAIN='''#include "lib.h"
#include <stdlib.h>
#include <stdint.h>
int main(void) { unsigned x = 1; for (int i = 0; i < 60000; ++i) { x = x * 1103515245u + 12345u; size_t a = (x >> 16) % 12, b = (x >> 20) % 12; uint8_t *s = malloc(a ? a : 1), *t = malloc(b ? b : 1);
 for (size_t j = 0; j < a; ++j) { x = x * 1103515245u + 12345u; s[j] = (x >> 16) % 6; } for (size_t j = 0; j < b; ++j) { x = x * 1103515245u + 12345u; t[j] = (x >> 16) % 6; }
 x = x * 1103515245u + 12345u; size_t n = (x >> 16) % 16; if (n == 15) n = SIZE_MAX; if (n == 14) n = PTRDIFF_MAX; if (n == 13) n = SIZE_MAX / 2 + 2; (void)f(s, a, t, b, n, (x >> 24) & 1); free(s); free(t); } return 0; }
'''
for f in open(L).read().split():
    t=open(f).read(); u,k=re.subn(r'fn f\(s: span<read,\s*u8>, t: span<read,\s*u8>, n: usize, c: bool\) -> usize','export(c) fn f(nonnull s: span<read,u8>, nonnull t: span<read,u8>, n: usize, c: bool) -> usize',t)
    if not k: c['形が違う']+=1; print('形が違う',f); continue
    u=re.sub(r'fn main\(\) -> unit \{ unit \}','',u)
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(u); q=subprocess.run([K,'--emit-c-library',d+'/lib',d+'/a.nl'],capture_output=True,text=True)
        if q.returncode: c['公開すると断る']+=1; print(f,q.stderr[:200]); continue
        open(d+'/m.c','w').write(MAIN); r=[]
        for cc in('gcc-14 -fsanitize=address,undefined -fno-sanitize-recover=all','clang -fsanitize=unsigned-integer-overflow,integer-divide-by-zero -fsanitize-trap=all'):
            q=subprocess.run(f'{cc} -w -std=c17 -O1 -c {d}/lib.c -o {d}/lib.o && {cc.split(" -fsanitize=unsigned")[0]} -w -std=c17 -O1 {d}/m.c {d}/lib.o -o {d}/x',shell=True,capture_output=True,text=True)
            if q.returncode: r.append('組めない '+q.stderr[:200]); continue
            try: q=subprocess.run(d+'/x',capture_output=True,text=True,timeout=20); r.append('0' if q.returncode==0 else f'異常{q.returncode}')
            except subprocess.TimeoutExpired: r.append('終わらない')
        c[' '.join(r)]+=1
        if r!=['0','0']: print(f,r)
print(dict(c))
