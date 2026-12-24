"""Run-time cost of the count: V's C list, and the model's output with and without the two checks."""
import sys, subprocess, tempfile, statistics as st
from mini import *; from run import *; import vlist as L
V=sys.argv[1]
DRV=r'''
#include <time.h>
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
static uint32_t lcg=1; static uint32_t rnd(void){lcg=lcg*1664525u+1013904223u;return lcg>>8;}
int main(int c,char**v){ size_t n=strtoul(v[1],0,10), ops=strtoul(v[2],0,10); double a,b; INIT
 a=now(); for(size_t i=0;i<n;i++) APPEND(i%250+1); b=now(); printf("%f ",(b-a)/n);
 a=now(); for(size_t i=0;i<ops;i++){ REMOVE_FIRST(i%250+1); APPEND((n+i)%250+1);} b=now(); printf("%f ",(b-a)/ops);
 size_t rep=ops/n+1; uint32_t s=0; a=now(); for(size_t i=0;i<rep;i++) s+=COUNT(i%250+1); b=now(); printf("%f ",(b-a)/((double)rep*n));
 a=now(); CLEAR; b=now(); printf("%f %u\n",(b-a)/n,s); return 0; }
'''
def src_c(): return f'''#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include "{V}/changes/change2/list.c"
#define INIT List l={{0,0}};
#define APPEND(k) list_append(&l,k)
#define REMOVE_FIRST(k) list_remove(&l,list_find(&l,k))
#define COUNT(k) (uint32_t)list_count(&l,k)
#define CLEAR list_clear(&l)
'''+DRV
def src_m():
    c=Checker(parse(L.CH['change2'])); c.check(); g=Gen(c).program()
    return '#define HOST\n'+g+r'''
uint32_t nl_input(void){return 0;} void nl_out(uint32_t v){(void)v;} void *nl_alloc(size_t n){return malloc(n);}
#define INIT struct NLdom ds={0}; V d=(V)&ds,h=0,t=0,x,k_; (void)k_;
#define APPEND(k) f_list_append(d,h,t,(V)(k),&h,&t,&k_)
#define REMOVE_FIRST(k) do{ f_list_find(d,h,(V)(k),&x); f_list_remove(d,h,t,x,&d,&h,&t,&x,&k_);}while(0)
static uint32_t cnt(V d,V h,V k){V r;f_list_count(d,h,k,&r);return (uint32_t)r;}
#define COUNT(k) cnt(d,h,(V)(k))
#define CLEAR f_list_clear(d,h,t,&d,&h,&t)
'''+DRV
with tempfile.TemporaryDirectory() as t:
    B={}
    for n,s,f in [('C (V, NDEBUG)',src_c(),['-DNDEBUG']),('model, unchecked',src_m(),['-DUNCHECKED']),('model, counted',src_m(),[])]:
        p=f'{t}/{len(B)}'; open(p+'.c','w').write(s); subprocess.run(['gcc-14','-std=gnu17','-O2','-w',*f,p+'.c','-o',p],check=True); B[n]=p
    print('ns per node: append | remove first + append | traverse | clear    (median of 9, runs interleaved)')
    for n,ops in ((1000,3000000),(1000000,3000000)):
        R={k:[] for k in B}
        for _ in range(9):
            for k,p in B.items(): R[k].append([float(x) for x in subprocess.run([p,str(n),str(ops)],capture_output=True,text=True,check=True).stdout.split()])
        assert len({r[4] for v in R.values() for r in v})==1
        for k,v in R.items(): print(f'n={n:8} {k:18}',' '.join(f'{st.median(c):7.2f} [{min(c):.2f}-{max(c):.2f}]' for c in list(zip(*v))[:4]))
