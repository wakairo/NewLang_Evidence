import sys,subprocess,copy
sys.path.insert(0,'/home/user/NewLang_Compiler/tests/p2429')
from nodes import *
import nodes
_r=nodes.runs
def sruns(st):
  try: yield from _r(st)
  except Exception: return
nodes.runs=sruns
nl,seed,want=sys.argv[1],int(sys.argv[2]),sys.argv[3]
bad=sys.argv[4] if len(sys.argv)>4 else None
sh=random_shape(seed); g=Generator(seed,sh,bad=bad); steps=g.steps
def tl(s): return [tl2(x) for x in s]
def tl2(x): return [tl(p) if isinstance(p,list) and False else p for p in x]
def ok(st):
  for style in (seed,seed,1,2,3,4,5):
    try:
      S=Source.__new__(Source); import types
      t=Source(sh,st,style).text
    except Exception: return False
    open('/tmp/w/m/r.nl','w').write(t); r=subprocess.run([nl,'/tmp/w/m/r.nl'],capture_output=True,text=True)
    if want in r.stderr: return True
  return False
def mut(x):
  return [mut(y) if isinstance(y,(list,)) else tuple(mut(z) if isinstance(z,list) else z for z in y) for y in x]
def lists(x,path=()):
  yield path
  for i,y in enumerate(x):
    for j,z in enumerate(y):
      if isinstance(z,list): yield from lists(z,path+((i,j),))
def edit(x,path,k):
  if not path: return x[:k]+x[k+1:]
  (i,j),*r=path; y=list(x[i]); y[j]=edit(y[j],r,k); return x[:i]+[tuple(y)]+x[i+1:]
def get(x,path):
  for i,j in path: x=x[i][j]
  return x
import random as R;r=R.Random(f'a{seed}');ar=r.random()<.3;print('outer',ar)
assert ok(steps),'no repro'
ch=True
while ch:
  ch=False
  for p in list(lists(steps)):
    try: n=len(get(steps,p))
    except Exception: continue
    for k in reversed(range(n)):
      t=edit(steps,p,k)
      if ok(t): steps=t; ch=True
ok(steps); print(open('/tmp/w/m/r.nl').read().split('fn f(')[1]); print(sh.declaration(),steps)
