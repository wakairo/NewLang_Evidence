import re,subprocess
s=open('/tmp/sp.c').read()
fs=re.findall(r'^static (\w+) (nl_fn_\d+)\((.*)\)\n\{',s,re.M)
F={}
for r,n,a in fs:
    if a=='void': continue
    ts=[' '.join(x.strip().split()[:2]) .replace('const ','') for x in a.split(',')]; F[len(ts),r]=(n,ts)
print(F)
g=s
def w(name,ret,params,n,args): return f'__attribute__((noinline)) {ret} {name}({params}) {{ return {n}({args}); }}\n'
m,mt=F[1,'uint32_t']; two=[(n,t) for r,n,a in fs if a.count(',')==1 for t in [[' '.join(x.strip().split()[:2]).replace('const ','') for x in a.split(',')]]]
fi=[x for x in two if x[1][1]=='uint8_t'][0]; co=[x for x in two if x[1][1]!='uint8_t'][0]
g+=w('p_max','uint32_t','const uint32_t*p,size_t n',m,f'({mt[0]}){{p,n}}')
g+=w('p_find','size_t','const uint8_t*p,size_t n,uint8_t x',fi[0],f'({fi[1][0]}){{p,n}},x')
g+=w('p_copy','size_t','uint8_t*d,size_t m,const uint8_t*p,size_t n',co[0],f'({co[1][0]}){{d,m}},({co[1][1]}){{p,n}}')
g+='''
__attribute__((noinline)) uint32_t c_max(const uint32_t*p,size_t n){uint32_t t=0;for(size_t i=0;i<n;++i)if(p[i]>t)t=p[i];return t;}
__attribute__((noinline)) size_t c_find(const uint8_t*p,size_t n,uint8_t x){for(size_t i=0;i<n;++i)if(p[i]==x)return i;return n;}
__attribute__((noinline)) size_t c_copy(uint8_t*d,size_t m,const uint8_t*p,size_t n){size_t i=0;for(;i<n&&i<m;++i)d[i]=p[i];return i;}
#include <stdio.h>
#include <time.h>
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
#define B(e) ({double b=1e30;for(int r=0;r<25;++r){double t=now();for(int k=0;k<reps;++k){x+=(e);__asm__ volatile(""::: "memory");}t=now()-t;if(t<b)b=t;}b/reps;})
static uint32_t U[4096];static uint8_t D[4096],S[4096];
int main(void){volatile size_t sink;size_t x=0;for(int i=0;i<4096;++i){U[i]=i*7919u;S[i]=i%200;}
size_t L[]={8,64,4096};for(int j=0;j<3;++j){size_t n=L[j];int reps=2000000/(int)(n+20);
printf("n=%zu max %.2f find %.2f copy %.2f\\n",n,B(p_max(U,n))/B(c_max(U,n)),B(p_find(S,n,255))/B(c_find(S,n,255)),B(p_copy(D,n,S,n))/B(c_copy(D,n,S,n)));}sink=x;(void)sink;}
'''
open('/tmp/bench.c','w').write(g)
for cc in('gcc-14','clang'):
  for o in('-O2','-O3'):
    r=subprocess.run([cc,'-std=gnu17',o,'/tmp/bench.c','-o','/tmp/bench'],capture_output=True,text=True)
    if r.returncode: print(cc,r.stderr[:300]); break
    print(cc,o); print(subprocess.run(['/tmp/bench'],capture_output=True,text=True).stdout)
