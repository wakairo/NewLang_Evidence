#!/usr/bin/env python3
"""looplink36.py の決まった形の総当たり（くり返しで持ち運ぶ ptr と置いたlink、2周）。usage: looplinkall36.py [after] 間隔 コンパイラ…（after はくり返しの後でたどる組）"""
import sys,subprocess,itertools,collections; import looplink36 as L
Q=[]
A=['x','y','z','t','nx','ny','nz','nt']
for init in ([None]*3,['y',None,None],['y','z',None],[None,'x',None],['z','z','z']):
  for start in 'xy':
    for carry in ('t','x','y','z','nt','ny'):
      for v in 'xyzt':
        for w in A:
          for st in (None,('set','y','z'),('set','y','t'),('set','t','z'),('set','x','ny')):
            for pos in (0,1):
              for fn in (0,1):
                put=('put',w,9,False); b=[('chk',v,[put],v)]
                if st: s=(*st,True); b=[s]+b if pos==0 else b+[s]
                elif pos: continue
                Q.append(dict(init=init,body=b,carry=carry,brk=False,fn=fn,n=2,start=start,end='x'))
if sys.argv[1]=='after':     # 置いたlinkや回数で変わるlinkを、くり返しの後でたどる
    sys.argv.pop(1); Q=[]
    for init in itertools.product([None,'x','y','z'],repeat=2):
      for st in itertools.product('xyz',('x','y','z','nx','ny','nz','None'),(0,1)):
        for st2 in (None,('y','x'),('x','z'),('y','nx')):
          for v in 'xyz':
            for w in ('nx','ny','nz'):
              for zero in (0,1):
                b=[('set',*st)]+([('set',*st2,True)] if st2 else [])
                Q.append(dict(init=[*init,None],body=b,carry='t',brk=False,fn=st[2],n=1+(len(Q)%7%3),start='x',end='x',zero=zero,after=[('chk',v,[('put',w,9,True)],v)]))
Q=Q[::int(sys.argv[1])]; V=sys.argv[2:]
from concurrent.futures import ThreadPoolExecutor
def one(P):
    t=L.text(P); return P,L.sim(P,0) or L.sim(P,1),[subprocess.run([v,'--check','/dev/stdin'],input=t,capture_output=True,text=True).returncode for v in V]
with ThreadPoolExecutor(4) as e: X=list(e.map(one,Q))
print(len(X),'悪',sum(x[1] for x in X))
for i,v in enumerate(V): W=[x for x in X if x[1] and not x[2][i]]; print(v,'誤受理',len(W),'良の受理',sum(not x[1] and not x[2][i] for x in X),'失う',sum(not x[1] and x[2][i] and not x[2][0] for x in X),W[:2])
