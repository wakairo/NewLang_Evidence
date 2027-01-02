import sys,importlib.util,subprocess,collections
src=open('/tmp/o/f2713/f2665/boolloop36.py').read().replace('\nmain()\n','\n'); g={}; exec(src,g)
def run(c,s):
    open('/dev/shm/l%d.nl'%s,'w').write(g['text'](g['make'](s))); q=subprocess.run([c,'--check','/dev/shm/l%d.nl'%s],capture_output=True,text=True); import os; os.unlink('/dev/shm/l%d.nl'%s); return q.returncode==0
from concurrent.futures import ThreadPoolExecutor as E
def one(s):
    P=g['make'](s)
    if g['bad'](P): return
    a,b=run(sys.argv[1],s),run(sys.argv[2],s)
    if a!=b: return s,a,P
L=[x for x in E(4).map(one,range(int(sys.argv[3]))) if x]
k=collections.Counter()
for s,a,P in L:
    k['lost' if a else 'new',P['enc'],P['side'],P['call'],P['where'],P['use'],P['ret']==P['brk']]+=1
for s,a,P in L[:400]:
    if a: print(s,{x:P[x] for x in('enc','side','s','lim','step','down','ic','ret','where','brk','out','call','L','again')})
print('----'); import os
def chk(c,t,n):
    p=f'/dev/shm/q{n}.nl'; open(p,'w').write(t); q=subprocess.run([c,'--check',p],capture_output=True,text=True); os.unlink(p); return q.returncode==0
k=collections.Counter()
for s,a,P in L:
    if not a or P['enc'] is None: continue
    t=g['text'](P); T=P['ty']; e='if (%s) {'%P['enc'].replace('u8',T); assert t.count(e)>=1
    t2=t.replace(e,'if (x > %s(5)) {'%T,1).replace(f'c: {T}) -> {T}',f'c: {T}, x: {T}) -> {T}',1).replace(f'd: bool, c: {T}) -> u8',f'd: bool, c: {T}, x: {T}) -> u8',1)
    import re
    i=t2.index('fn go'); t2=t2[:i]+re.sub(r'f\(((?:[^()]|\(\w*\))*)\)(;)',r'f(\1, x);',t2[i:])
    k['int cond: m0',chk(sys.argv[1],t2,1),'m1',chk(sys.argv[2],t2,2)]+=1
print(k)
