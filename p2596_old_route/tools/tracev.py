"""Values that the C of a program gives to its scalar names, in the order of the run. usage: trace.py BIN FILE"""
import re,subprocess,sys,tempfile,os
T=r'(?:u?int(?:8|16|32|64)_t|size_t|uintptr_t|intptr_t|ptrdiff_t|_Bool)'
def trace(b,f,asis=False):
    q=subprocess.run([b,f],capture_output=True,timeout=60)
    if q.returncode: return ('c%d'%q.returncode,[])
    c=q.stdout.decode()
    c=re.sub(r'^( *)((?:const )?%s nl_local_(\d+) = [^;]*;)'%T,r'\1\2 NL_T(\3);',c,flags=re.M)
    h='#include <stdio.h>\n#define NL_T(n) fprintf(stderr,"%d %llu\\n",n,(unsigned long long)(nl_local_##n))\n'
    with tempfile.TemporaryDirectory(dir='/dev/shm') as d:
        open(d+'/a.c','w').write(h+c)
        g=subprocess.run(['gcc-14','-std=c17','-O0','-w','-o',d+'/a',d+'/a.c'],capture_output=True,text=True)
        if g.returncode: return ('cc '+g.stderr[:200],[])
        try: r=subprocess.run([d+'/a'],capture_output=True,timeout=10)
        except subprocess.TimeoutExpired: return ('T',[])
        L=[l.split() for l in r.stderr.decode('latin1').split('\n') if re.fullmatch(r'\d+ \d+',l)]
        return (r.returncode,[int(x[1]) for x in L],r.stdout)
def sub(a,b):
    i=iter(b); return all(x in i for x in a)
if __name__=='__main__':
    import concurrent.futures as F,collections
    if len(sys.argv)==3: print(trace(*sys.argv[1:])); sys.exit()
    A,B,L=sys.argv[1:4]; fs=[l for l in open(L).read().split('\n') if l]
    c=collections.Counter()
    def one(f): return f,trace(A,f),trace(B,f)
    with F.ThreadPoolExecutor(3) as p:
        for f,x,y in p.map(one,fs):
            k='same' if x==y else ('exit' if x[0]!=y[0] else 'part' if sub(x[1],y[1]) else 'DIFF')
            c[k]+=1
            if k in('exit','DIFF'): print(k,f,str(x)[:150],str(y)[:150])
    print(c)
