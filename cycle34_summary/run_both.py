import sys,subprocess,os,collections as C
from concurrent.futures import ThreadPoolExecutor
A,B,L=sys.argv[1:4]
fs=[f for f in open(L).read().split() if b'export(c)' not in open(f,'rb').read()]
os.makedirs('/tmp/rc',exist_ok=True)
def go(i):
    f=fs[i]; o=[]
    for k,b in(('a',A),('b',B)):
        p=f'/tmp/rc/{i}{k}'
        r=subprocess.run([b,f],capture_output=True)
        if r.returncode: return f,'refused'
        open(p+'.c','wb').write(r.stdout)
        g=subprocess.run(['gcc-14','-O1','-w','-include','/tmp/track.h',p+'.c','-o',p],capture_output=True,text=True)
        if g.returncode: o.append(('CC',g.stderr[:200]));continue
        x=[]
        for n in ('-1','0','1','2'):
            try:q=subprocess.run([p],capture_output=True,timeout=10,env={**os.environ,'NLF':n});x.append((q.returncode,q.stdout,q.stderr))
            except subprocess.TimeoutExpired:x.append('T')
        o.append(x)
        os.unlink(p);os.unlink(p+'.c')
    if o[0]!=o[1]: return f,'DIFF',o
    return f,('cc' if o[0][0]=='CC' else 'same+alloc' if any(b'A0 ' not in (z[2] if z!='T' else b'') for z in o[0]) else 'same')
c=C.Counter()
with ThreadPoolExecutor(4) as p:
    for r in p.map(go,range(len(fs))):
        c[r[1]]+=1
        if r[1] in('DIFF','cc'): print(r)
print(len(fs),c)
