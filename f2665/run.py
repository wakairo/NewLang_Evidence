"""python3 run.py newlangc…  受理を数え、受理した物をCのライブラリにして、条件4通り×確保の失敗0〜6回目で ASan+UBSan で動かす"""
import sys,subprocess,tempfile,os,collections
from concurrent.futures import ThreadPoolExecutor
import chosen
DRV='''#include "x.h"
#include <stdio.h>
#include <stdlib.h>
static int left=-1; static long live; void*__real_malloc(size_t); void*__real_calloc(size_t,size_t); void __real_free(void*);
void*__wrap_malloc(size_t n){ if(left==0){left=-1;return 0;} if(left>0)left--; void*p=__real_malloc(n); if(p)live++; return p;}
void*__wrap_calloc(size_t a,size_t n){ if(left==0){left=-1;return 0;} if(left>0)left--; void*p=__real_calloc(a,n); if(p)live++; return p;}
void __wrap_free(void*p){ if(p)live--; __real_free(p);}
int main(void){ for(int f=-1;f<12;f++) for(int q=0;q<4;q++){ left=f; live=0; unsigned r=go(q&1,q>>1); left=-1; if(live){printf("LEAK %ld f=%d q=%d\\n",live,f,q); return 9;} (void)r; } return 0; }'''
def run(k,t,body=True):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/x.nl','w').write(t); q=subprocess.run([k,'--check',d+'/x.nl'],capture_output=True,text=True)
        os.mkdir(d+'/o'); l=subprocess.run([k,'--emit-c-library',d+'/o/x',d+'/x.nl'],capture_output=True,text=True)
        g=(q.stderr+l.stderr); g=g[g.find('[')+1:g.find(']')] if '[' in g else ''
        r=''
        if l.returncode==0:
            open(d+'/o/d.c','w').write(DRV); z=subprocess.run(['gcc-14','-O1','-g','-w','-fsanitize=address,undefined','-fno-sanitize-recover=all','-Wl,--wrap=malloc,--wrap=calloc,--wrap=free','x.c','d.c','-o','d'],cwd=d+'/o',capture_output=True,text=True)
            if z.returncode: r='BADC '+z.stderr[:200]
            else:
                e=subprocess.run([d+'/o/d'],capture_output=True,text=True,timeout=60); r='動いた' if e.returncode==0 else '壊れた '+(e.stdout+e.stderr)[:300]
        return q.returncode,l.returncode,g,r
if __name__=='__main__':
    V='-v' in sys.argv; G=chosen.gen()
    for k in [a for a in sys.argv[1:] if a!='-v']:
        with ThreadPoolExecutor(4) as p: R=list(p.map(lambda g: run(k,g[3]),G))
        c=collections.Counter(); dg=collections.Counter()
        for (n,kd,ok,t,b),(q,l,g,r) in zip(G,R):
            o=n.split('/')[0]; c[f'{o} {ok}'+('受理' if q==0 else '断る')]+=1
            if (q==0)!=(l==0): c[o+' 食い違い']+=1; print('食い違い',n,q,l,g)
            if ok=='悪' and (q==0 or l==0): print('!!! 誤受理',n,r)
            elif r and r!='動いた': print('!!!',n,r)
            if q not in(0,3) and q!=1 or 'INTERNAL' in g: print('異常',n,q,g)
            dg[ok+' '+g]+=q!=0
            if V: print(ok,n,q,l,g,r)
        print(k,len(G),dict(sorted(c.items()))); print(dg.most_common(14))
