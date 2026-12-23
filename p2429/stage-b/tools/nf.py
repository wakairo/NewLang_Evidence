import sys,subprocess,os,random
sys.path.insert(0,'/home/user/NewLang_Compiler/tests/p2429')
from nodes import *
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
nl,lo,hi=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); native='native' in sys.argv
D='/tmp/w/m/nf'; os.makedirs(D,exist_ok=True)
def one(seed):
  sh=random_shape(seed); g=Generator(seed,sh); r=random.Random(f'a{seed}')
  ar=[r.choice(AROUND)] if r.random()<.3 else []
  un=OTHERS if ar or r.random()<.3 else ''
  s=Source(sh,g.steps,seed,un,ar); f=f'{D}/{seed}'
  open(f+'.nl','w').write(s.text)
  p=subprocess.run([nl,f+'.nl'],capture_output=True,text=True)
  if p.returncode: return seed,(p.stderr.strip().splitlines() or [f'rc{p.returncode}'])[0].split('/')[-1][:150],0
  if native:
    open(f+'.c','w').write(p.stdout)
    fl=random.Random(seed).choice((['-O0'],['-O2'],['-O2','-fsanitize=address,undefined','-fno-sanitize-recover=all']))
    c=subprocess.run(['/tmp/w/bin/gcc','-std=c17','-pedantic-errors',*fl,'-Wall','-Wextra','-Werror','-Wl,--wrap=malloc,--wrap=free',f+'.c','/home/user/NewLang_Compiler/tests/p2429/trace.c','-o',f+'.x'],capture_output=True,text=True)
    if c.returncode: return seed,'CC '+c.stderr[:300],0
    ms={}
    base=[Machine(g.steps,x) for x in INPUTS]
    n=len(ar)
    # whole-program modes: number requests across both calls
    tot=sum(m.requests+n for m in base)
    for k,later,fails in failures(tot):
      if k>12: break
      tr=[];q=0
      for x in INPUTS:
        if n:
          q+=1
          if fails(q): tr.append(f'N{q}'); continue
          tr.append(f'A{q}'); own=q
        m=Machine(g.steps,x,lambda rq,q=q:fails(rq+q)); tr+=[t[0]+str(int(t[1:])+q) for t in m.trace]; q+=m.requests
        if n: tr.append(f'F{own}')
      x=subprocess.run([f+'.x'],capture_output=True,text=True,env=dict(os.environ,P2429_FAIL=str(k),P2429_LATER=str(int(later))))
      if x.returncode or x.stdout.split()!=tr: return seed,f'RUN k={k},{later} rc={x.returncode} {x.stderr[:200]}\n got {x.stdout}\n want {" ".join(tr)}',0
    os.unlink(f+'.x');os.unlink(f+'.c')
  return seed,'ok',len(s.text)
c=Counter()
for seed,r,_ in ThreadPoolExecutor(4).map(one,range(lo,hi)):
  k=r if r=='ok' else (r[r.index('['):r.index(']')+1] if '[' in r and 'RUN' not in r[:4] else r[:6]); c[k]+=1
  if r!='ok' and c[k]<=6: print(seed,r)
print(c)
