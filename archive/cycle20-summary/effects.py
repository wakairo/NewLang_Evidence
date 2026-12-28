"""effects.py COMPILER SEED COUNT [--big] [--env "A=1"] [--option=...]: are the effects that a candidate records complete? (#2596, stage A)
The programs are those of refs.py. The candidate prints, for each function that it has checked, lines of this form on stderr
(the rest is ignored; any other form can be read by changing `lines`):
    EFFECT <function> <parameter> <place> <none|write|exchange|unknown>
<place> is the path from the parameter with dots, `[]` for the elements of an array, `.` for the whole of what a ref points to:
    EFFECT put b used write        EFFECT put b data[] write        EFFECT put b data none       EFFECT fresh b data exchange
A line for a place also speaks for all places inside it that have no line of their own. No line, or `unknown`, promises nothing.
MISSED: `none` for a place that a run did write or exchange (an equal value counts), or `write` for an array that a run exchanged.
     This does not need today's check, so it also finds what today's other limits hide.
TOO MUCH: `write` or `exchange` where the text has no such operation: not an error, but the caller loses facts.
  effects.py --self SEED COUNT : takes the true effects, drops one at a time, and says how many of the drops this tool finds."""
import sys,collections,subprocess,tempfile,pathlib,os,re
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent)); import refs
def lines(text):
    E={}
    for l in text.split('\n'):
        w=l.split()
        if len(w)==5 and w[0]=='EFFECT': E.setdefault(f'{w[1]}/{w[2]}',{})['' if w[3]=='.' else w[3]]=w[4]
    return E
ARRAYS={'data','left.data','right.data','rows'}
def said(E,k,x):
    e=E.get(k)
    while e is not None:
        if x in e: return e[x]
        if x=='': return None
        x=x[:-2] if x.endswith('[]') else x.rpartition('.')[0]
def judge(E,may,seen):
    missed=[]; much=[]; right=0; silent=0
    for k,m in may.items():
        s=set(seen.get(k,())); gone={x for x in s if x in ARRAYS}
        for x in s:
            if x.endswith('[]') and x[:-2] in gone or any(x.startswith(g+'[]') for g in gone): continue   # the elements left with the old array
            v=said(E,k,x)
            if v=='none' or v=='write' and x in ARRAYS: missed.append((k,x,v))
            elif v in(None,'unknown'): silent+=1
            else: right+=1
        for x,v in E.get(k,{}).items():
            if v in('write','exchange') and x and not any(y==x or y.startswith((x+'.',x+'[')) or x.startswith((y+'.',y+'[')) for y in m): much.append((k,x,v))
    return missed,much,right,silent
def one(j):
    comp,seed,big,env,opt=j; t,may,_=refs.make(seed,big); (o,_),seen=refs.oracle(t)
    if comp is None:                                    # --self
        F=lambda drop: {k:{**{x:'exchange' if x in ARRAYS else 'write' for x in m if (k,x)!=drop},**({drop[1]:'none'} if drop and drop[0]==k else {})} for k,m in may.items()}
        assert not judge(F(None),may,seen)[0]; D=[(k,x) for k,m in may.items() for x in m]; return seed,len(D),sum(bool(judge(F(d),may,seen)[0]) for d in D)
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as f:
        f.write(t); f.flush(); q=subprocess.run([comp,'--check',*opt,f.name],capture_output=True,text=True,errors='replace',env=dict(os.environ,**env),timeout=300)
    E=lines(q.stderr); return seed,len(E),judge(E,may,seen)
def main():
    v=sys.argv[1:]; env={}; big='--big' in v; opt=[x[9:] for x in v if x.startswith('--option=')]
    if '--env' in v: i=v.index('--env'); env=dict(x.split('=',1) for x in v[i+1].split()); del v[i:i+2]
    v=[x for x in v if x!='--big' and not x.startswith('--option=')]; me=v[0]=='--self'; J=[(None if me else v[0],int(v[1])*1000000+i,big,env,opt) for i in range(int(v[2]))]
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(one,J,chunksize=8))
    if me: print(f'{len(R)} programs, {sum(r[1] for r in R)} effects dropped one at a time, found {sum(r[2] for r in R)}'); return
    print(f'{len(R)} programs, parameters with a line {sum(r[1] for r in R)}; places that a run changed: said {sum(r[2][2] for r in R)}, not said {sum(r[2][3] for r in R)}; MISSED {sum(len(r[2][0]) for r in R)}; too much {sum(len(r[2][1]) for r in R)}')
    for r in R:
        for k,x,w in r[2][0][:2]: print('MISSED',r[0],k,x or '.',w)
if __name__=='__main__': main()
