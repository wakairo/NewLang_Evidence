# 乱数で作って受理された例を、ASan/UBSan/LSan で動かす。python3 randrun.py owner|ccall 開始 終了 newlangc
#   owner：確保の失敗を1つずつ入れる。ccall：Cの側は、渡された範囲の全部に乱数を書き、読む。CHECKを通りCを出せない例もここで見える
import sys,subprocess,tempfile,collections,re
import owner,ownrand,crand,ccall
H='#pragma once\n#include <stdint.h>\n#include <stddef.h>\n#include <stdbool.h>\n#define Z size_t\ntypedef struct List{Z v;}List; typedef struct Item{Z v;}Item;\nZ num(void); Z same(Z); uint8_t small(void); bool yes(void); void w1(Z*); void r1(const Z*); void wb(bool*); void wa(Z*); void ra(const Z*); void ws(uint8_t*,Z); void rs(const uint8_t*,Z); void wz(Z*,Z); Z rz(const Z*,Z); void wo(Z*,Z); void mv(Z*,Z,const Z*,Z); void oo(Z*,Z,const Z*,Z); void xy(Z*,const Z*); void lput(List*,const Z*,Z); Z lnum(const List*); void ltwo(List*,const List*); void litem(List*,const Item*);\n'
HOST='#include "prod.h"\n#include "u.h"\n#include <stdlib.h>\nstatic Z R(void){static const Z W[]={0,1,2,3,5,9};return W[rand()%6];}\nZ num(void){return R();} bool yes(void){return rand()&1;} void w1(Z*p){*p=R();} void wz(Z*p,Z n){for(Z i=0;i<n;i++)p[i]=R();} Z rz(const Z*p,Z n){Z s=0;for(Z i=0;i<n;i++)s^=p[i];return s;} void wo(Z*p,Z n){wz(p,n);} void mv(Z*p,Z n,const Z*q,Z m){Z s=rz(q,m);for(Z i=0;i<n;i++)p[i]=s%4;}\nint main(int c,char**v){srand(atoi(v[1]));for(int i=0;i<200;i++)go(3,rand()&1);return 0;}\n'
def crun(K,t):
    with tempfile.TemporaryDirectory() as d:
        w=lambda f,x:open(f'{d}/{f}','w').write(x)
        w('prod.h',H); w('host.c',HOST); w('i.nl',re.sub(r'fn main\(\).*','export(c) fn go(n: usize, c: bool) -> unit { f(n, c) }',t))
        q=subprocess.run([K,'--emit-c-library',d+'/u',d+'/i.nl','--c-header','prod.h'],capture_output=True,text=True)
        if q.returncode: return 'emit '+q.stderr[:200]
        q=subprocess.run(f'gcc-14 -std=gnu17 -O1 -g -w -fsanitize=address,undefined -fno-sanitize-recover=all -Wl,--unresolved-symbols=ignore-all -I{d} {d}/host.c {d}/u.c {d}/u_extern.c -o {d}/x',shell=True,capture_output=True,text=True)
        if q.returncode: return 'cc '+q.stderr[:300]
        for s in '12':
            q=subprocess.run([d+'/x',s],capture_output=True,text=True)
            if q.returncode: return ('overlap' if 'ranges overlap' in q.stderr and 'ERROR' not in q.stderr else 'exit '+q.stderr[:300])
    return 'ran'
m,a,b,K=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; c=collections.Counter()
for i in range(a,b):
    if m=='owner': t=owner.D1+ownrand.one(i)[0]+'fn main() -> unit { '+' '.join(f'f({r});' for r in owner.RUN)+' unit }\n'
    else: t=crand.make(i)[0]
    if ccall.chk(K,t)!='OK': continue
    r=owner.run(K,t) if m=='owner' else crun(K,t); c[r[:8]]+=1
    if r not in('ran','overlap'): print('!!!',i,r)
print(m,a,b,dict(c))
