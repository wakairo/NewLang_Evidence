# 指定なし、one、some、落ちる子（どの時点でも）で、停止コード・標準出力・最初の診断が同じか
import subprocess,sys,os,collections
from concurrent.futures import ThreadPoolExecutor
X,Y='/tmp/b2-b/newlangc','/tmp/w/crash'
fs=[d+'/'+f for d in('/tmp/trk','/tmp/pool') for f in sorted(os.listdir(d))]; fs=fs[::int(sys.argv[1])]
def r(k,*a): q=subprocess.run([k,*a],capture_output=True,timeout=100); return q.returncode,q.stdout,q.stderr
def one(f):
    a=r(X,'--check',f); w=[]
    if a[0]==0: a=r(X,f); L=[r(X,'--errors=one',f),r(X,'--errors=some',f),r(Y,'--errors=some',f)]; w=['受理で違う' for b in L if b!=a]
    else:
        for n,b in(('one',r(X,'--check','--errors=one',f)),('some',r(X,'--check','--errors=some',f)),('落ちる子',r(Y,'--check','--errors=some',f)),('Cの出力でsome',r(X,'--errors=some',f)),('Cの出力',r(X,f))):
            if b[0]!=a[0] and not(n.startswith('C') and a[0]!=3): w.append(n+' 終了')
            if b[1]!=a[1] and not n.startswith('C'): w.append(n+' stdout')
            if not b[2].startswith(a[2]): w.append(n+' 最初の診断')
        if r(X,f)[:2]!=r(X,'--errors=some',f)[:2]: w.append('Cの出力で違う')
    return f,a[0],w
c=collections.Counter()
with ThreadPoolExecutor(2) as p:
    for f,k,w in p.map(one,fs):
        c['受理' if k==0 else '断る']+=1
        for x in w: c[x]+=1; c[x]<3 and print('!!!',x,f)
print(dict(c))
