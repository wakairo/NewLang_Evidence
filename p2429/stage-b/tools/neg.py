import sys,subprocess,os,random
sys.path.insert(0,'/home/user/NewLang_Compiler/tests/p2429')
from nodes import *
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
nl,lo,hi=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
D='/tmp/w/m/neg'; os.makedirs(D,exist_ok=True)
def kind(steps):
  ks=set()
  for x in INPUTS:
    for _,_,fails in failures(7):
      try: Machine(steps,x,fails)
      except Broken as b: ks.add(str(b))
      except KeyError as b: ks.add('key')
  return ks
def one(t):
  seed,bad=t
  sh=random_shape(seed); g=Generator(seed,sh,bad=bad)
  if not g.broken: return t,None,None
  import nodes
  k=kind(g.steps)
  if not k: return t,'NOTBROKEN',''
  class S(Source): pass
  s=Source(sh,g.steps,None)
  f=f'{D}/{bad}-{seed}'
  open(f+'.nl','w').write(s.text)
  p=subprocess.run([nl,f+'.nl'],capture_output=True,text=True)
  if not p.returncode: return t,'ACCEPTED '+str(k),''
  e=p.stderr
  return t,e[e.index('['):e.index(']')+1]+' '+','.join(sorted(k)),e.splitlines()[0]
for bad in ('stale','stale-ptr','twice','domain','early','leak'):
  c=Counter();ex={}
  for t,r,e in ThreadPoolExecutor(4).map(one,[(s,bad) for s in range(lo,hi)]):
    if r: c[r]+=1; ex.setdefault(r,(t[0],e))
  print(bad,sum(c.values()))
  for r,n in c.most_common(): print('   ',n,r,ex[r][0])
