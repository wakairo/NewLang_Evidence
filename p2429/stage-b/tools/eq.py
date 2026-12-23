import sys,subprocess,os,random,re
sys.path.insert(0,'/home/user/NewLang_Compiler/tests/p2429')
from nodes import *
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
nl,lo,hi=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
D='/tmp/w/m/eq'; os.makedirs(D,exist_ok=True)
A={'one':(1,('next','payload')),'three':(3,('next','prev','child','payload'))}
def run(f,t):
  open(f,'w').write(t); p=subprocess.run([nl,f],capture_output=True,text=True)
  return 'ok' if not p.returncode else p.stderr[p.stderr.index('['):p.stderr.index(']')+1]
def one(t):
  seed,k,bad=t; n,names=A[k]
  sh=Shape(n,['u8'],names=names); g=Generator(seed,sh,bad=bad,size=random.Random(seed).choice((1,2,6)))
  o=list(range(n+1)); o=o[-1:]+o[:-1]; sr=Shape(n,['u8'],o,names=names)
  base=Source(sh,g.steps,None if bad else seed).text
  random.seed(1)
  v={'base':base,'order':base.replace(sh.declaration(),sr.declaration()),
     'names':re.sub(r'\b(next|prev|child|payload)\b',lambda m:{'next':'fwd','prev':'back','child':'extra','payload':'num'}[m[0]],base),
     'type':re.sub(r'\bNode\b','Item',base),'extra':OTHERS+base,'after':base.replace('fn main','struct Late { q: u16 }\nfn main')}
  return t,{x:run(f'{D}/{k}-{seed}-{bad}-{x}.nl',y) for x,y in v.items()}
c=Counter()
for t,r in ThreadPoolExecutor(4).map(one,[(s,k,b) for s in range(lo,hi) for k in A for b in (None,'stale','stale-ptr','twice','early','leak')]):
  s=tuple(sorted(set(r.values()))); c[s]+=1
  if len(s)>1 and c[s]<4: print(t,r)
for k,n in c.most_common(): print(n,k)
