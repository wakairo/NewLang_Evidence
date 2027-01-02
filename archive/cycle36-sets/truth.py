#!/usr/bin/env python3
"""truth.py NEWLANGC [--seed S] [--size K] -- the short standing set: every program has an answer that comes from the way it was made or from a model that runs it, never from an older compiler (after #2710 and #2713, which no comparison with a base could show).
One line for each table; exit 1 if a wrong program is accepted, if fewer right ones are accepted than the floor (a compiler that refuses all would else pass), or if a program that was run gives another value. GCC 14 first in PATH. About one minute on four cores; --size 4 takes four times the programs."""
import os,re,subprocess,sys,time
a=sys.argv[1:]; seed,size=1,1
if '--seed' in a: i=a.index('--seed'); seed=int(a[i+1]); del a[i:i+2]
if '--size' in a: i=a.index('--size'); size=int(a[i+1]); del a[i:i+2]
C=os.path.abspath(a[0]); D=os.path.dirname(os.path.abspath(__file__)); bad=0
e=lambda n:str(max(1,n//size)); k=lambda n:str(n*size); s=str(seed)
T=[ # what it asks, script, arguments, environment, least share of right programs that are accepted (main daaf8415 less a tenth)
('an early return in an arm','armreturn.py',['--every',e(5)],{},.88),
('every way out of a function','ways.py',['--random',s,k(3000),'--run','30'],{},.77),
('functions that make and end owners','makers.py',['--loops','--random',s,k(3000),'--run','30'],{},.59),
('links that a loop carries','looplink.py',['--random',s,k(1500),'--run','30'],{},.61),
('links that a function leaves','leaves.py',[],{'EVERY':e(7)},.86),
('facts from before an update','stale.py',[],{'EVERY':e(7)},.73),
('effects that meet, in place and called','cross.py',['--every',e(131),'--from','3'],{},.76),
('the same, called in a loop','cross.py',['--loops','--every',e(131),'--from','3'],{},.47),
('one place under two parameters','overlap.py',['--pairs',s,k(600)],{},.79),
]
t0=time.time()
for what,f,x,env,least in T:
    t=time.time(); q=subprocess.run([sys.executable,f'{D}/{f}',C,*x],capture_output=True,text=True,env={**os.environ,'RUN':'40',**env}); o=q.stdout; n=re.escape(os.path.basename(C))
    w=re.search(r'WRONG ACCEPTED (\d+)',o); r=re.search(r'\bright (\d+)',o); ok=re.search(rf"{n}:? right (?:accepted )?\{{.*?'accepted': (\d+)",o)
    run=re.search(r'^\s*run (.*)',o,re.M); run=run[1] if run else ''; other='DIFFERS' in run or 'no C' in run
    if not(w and r): print('FAILED',what,'| the table did not run:',(q.stderr or o)[-300:]); bad=1; continue
    share=int(ok[1] if ok else 0)/max(1,int(r[1])); b=int(w[1])>0 or share<least or other; bad|=b
    print('FAILED' if b else 'ok    ',f'{what}: wrong ones accepted {w[1]}, right ones accepted {share:.0%} of {r[1]} (floor {least:.0%})'+(', another value or no C: '+run[:150] if other else '')+f', {time.time()-t:.0f}s',flush=True)
print('all ok' if not bad else 'FAILED',f'{time.time()-t0:.0f}s'); sys.exit(bad)
