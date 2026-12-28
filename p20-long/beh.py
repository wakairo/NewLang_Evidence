import subprocess,re
from concurrent.futures import ThreadPoolExecutor
B='/tmp/p20/arel/newlangc'
def chain(n,a):
    c=a
    for i in range(n): c=c-1 if c>i else c
    return c
def loops(n,a,b):
    pass
W={'chain':(lambda n,a,b:chain(n,a)),'ret':(lambda n,a,b:a),'flat':(lambda n,a,b:a),
   'loop':(lambda n,a,b:1000 if n<1000 else n)}
def one(j):
    k,n=j; src=open(f'w{k}-{n}.nl').read().replace('fn f(','export(c) fn f(').replace('fn main() -> unit { unit }\n','')
    d=f'run/{k}{n}'; subprocess.run(['mkdir','-p',d]); open(d+'/a.nl','w').write(src)
    p=subprocess.run([B,'--emit-c-library',d+'/lib',d+'/a.nl'],capture_output=True,text=True)
    if p.returncode: return k,n,'emit',p.stderr[:200]
    ls=subprocess.run(['ls',d],capture_output=True,text=True).stdout.split()
    h=[x for x in ls if x.endswith('.h')][0]; c=[x for x in ls if x.endswith('.c')][0]
    V=[0,1,2,5,63,64,65,99,100,199,200,777,5000]
    open(d+'/t.c','w').write(f'#include "{h}"\n#include <stdio.h>\nint main(void){{unsigned v[]={{{",".join(map(str,V))}}};for(int b=0;b<2;b++)for(int i=0;i<{len(V)};i++)printf("%u\\n",(unsigned)f(v[i],b));}}')
    q=subprocess.run(['gcc-14','-std=c17','-O1','-w','-o',d+'/t',d+'/t.c',d+'/'+c],capture_output=True,text=True)
    if q.returncode: return k,n,'cc',q.stderr[:300]
    o=list(map(int,subprocess.run([d+'/t'],capture_output=True,text=True).stdout.split()))
    e=[W[k](n,a,b) for b in(0,1) for a in V]
    return k,n,'same' if o==e else ('DIFF',o[:14],e[:14])
with ThreadPoolExecutor(3) as p:
    for r in p.map(one,[(k,n) for k in W for n in(100,200)]+[('chain',500),('ret',500)]): print(*r)
