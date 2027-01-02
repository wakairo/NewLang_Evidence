"""mutants in parallel: semantic_check.c alone is compiled again. usage: mkp.py [names]; extra mutants in /tmp/q/extra.py"""
import sys,subprocess,os,shlex
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/tmp/q')
from mk import M
if os.path.exists('/tmp/q/extra.py'): from extra import X; M=M|X
B='/tmp/b/m'; S='/tmp/w/mu/src/'; C=subprocess.run(['ninja','-C',B,'-t','commands','newlangc'],capture_output=True,text=True).stdout.split('\n')
link=[l for l in C if ' -o newlangc ' in l][0]; cc={f:[l for l in C if l.endswith('/src/'+f)][0] for f in ('semantic_check.c','main.c')}
def go(k):
    d,a,b,*f=M[k]; f=f[0] if f else 'semantic_check.c'; t=open(S+f).read()
    if t.count(a)!=1: return k,d,'places',t.count(a)
    p=S+f'zz_{k}.c' if f.endswith('.c') else None
    unit=f if f.endswith('.c') else 'main.c'
    if not p: # a header of main.c: a copy of the directory
        return k,d,'header'
    open(p,'w').write(t.replace(a,b)); o=f'/tmp/q/m/{k}.o'; c=cc[f]; obj=[x for x in shlex.split(c) if x.endswith(f+'.o')][0]
    x=[w for w in shlex.split(c) if w not in('-Werror','-O3')]; i=x.index('-MF'); del x[i:i+2]; x=[w for w in x if w not in('-MD',)]; i=x.index('-MT'); del x[i:i+2]
    x[x.index('-o')+1]=o; x[-1]=p; x+=['-O1','-w']
    r=subprocess.run(x,cwd=B,capture_output=True,text=True); os.remove(p)
    if r.returncode: return k,d,'no build',r.stderr[:300]
    l=link.replace(' -o newlangc ',f' -o /tmp/q/m/{k} '); ar=[w for w in l.split() if w.endswith('.a')]
    l=l.replace(': && ','',1).replace(' && :','')
    r=subprocess.run(l.replace(f' -o /tmp/q/m/{k} ',f' {o} -o /tmp/q/m/{k} -Wl,--allow-multiple-definition '),shell=True,cwd=B,capture_output=True,text=True); os.remove(o)
    return k,d,'built' if r.returncode==0 else r.stderr[-300:]
if __name__=='__main__':
    with ThreadPoolExecutor(4) as x:
        for r in x.map(go,sys.argv[1:] or M): print(*r,flush=True)
