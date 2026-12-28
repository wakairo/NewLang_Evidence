"""audit.py COMPILER SEED COUNT [--big] [--break effects|relations]: the summaries of `newlangc --audit-summaries` (PR 2602) against runs (#2596, stage A).
The programs are those of refs.py. No answer comes from a compiler:
 effects    a place of a parameter that a run changed or exchanged must stand in the summary (the judge of effects.py)
 relations  at every return of every call in the runs: the range, at_most, at_least, entry_value_of of a result that is a number, and `returns`
The candidate's own comparison (`wrong`) is counted beside them. --break spoils each summary once, to see what this tool finds."""
import sys,json,subprocess,tempfile,collections,random,pathlib
from concurrent.futures import ProcessPoolExecutor
H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H)); import refs,effects; pank=refs.pank
CALLS=[]
class Note(refs.Watch):
    def run(s,l,name,args):
        a={n:v[1] for (n,_),v in zip(s.p.fns[name][0],args) if isinstance(v,tuple)}; v=super().run(l,name,args); CALLS.append((name,a,v)); return v
refs.Watch=Note
def summaries(c,t):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as f:
        f.write(t); f.flush(); q=subprocess.run([c,'--audit-summaries',f.name],capture_output=True,text=True,timeout=300)
    L=[json.loads(l) for l in q.stdout.split('\n') if l.startswith('{')]; return q.returncode,{d['function']:d for d in L if 'function' in d},next((d for d in L if 'calls' in d),None)
def holds(r,a,v):
    """None: this relation is not one that is checked here"""
    if r['place']!='.' or not isinstance(v,tuple): return None
    x=v[1]; o=[]
    if 'from' in r: o.append(r['from']<=x<=r['to'])
    if 'entry_value_of' in r and r['entry_value_of'] in a: o.append(x==a[r['entry_value_of']])
    o+=[x<=a[n] for n in r.get('at_most',()) if n in a]+[x>=a[n] for n in r.get('at_least',()) if n in a]
    return all(o) if o else None
def spoil(S,seed,what):
    """one wrong summary: an effect that a run needs is left out, or the bound of a result is one too tight"""
    r=random.Random(seed)
    if what=='relations':
        seen=collections.defaultdict(list)
        for n,a,v in CALLS:
            if isinstance(v,tuple): seen[n].append((a,v[1]))
        c=[(n,i) for n in S if n in seen for i,x in enumerate(S[n]['relations']) if x['place']=='.' and 'from' in x]
        if not c: return False
        n,i=r.choice(c); top=max(v for _,v in seen[n]); S[n]['relations'][i]['to']=top-1; return True
    return False
def one(j):
    c,seed,kind,brk=j; CALLS.clear(); t,may,_=refs.make(seed,kind=='big'); (o,why),seen=refs.oracle(t); rc,S,total=summaries(c,t); made=spoil(S,seed,brk) if brk else True
    E={}; bad=[]; n=collections.Counter()
    for k in may:
        f,p=k.split('/'); d=S.get(f)
        if d and d['collected'] and d['effects_known'] and d['unused'] is None:
            E[k]={'':'none',**{('' if e['place']=='.' else e['place']):{'Change':'write','Exchange':'exchange'}.get(e['kind'],'unknown') for e in d['effects'] if e['parameter']==p}}; n['parameters']+=1
    if brk=='effects':
        c2=[(k,x) for k in E for x in seen.get(k,()) if not x.endswith('[]')]; made=bool(c2)
        if made:
            k,x=random.Random(seed).choice(c2); y=x
            while y and y not in E[k]: y=y.rpartition('.')[0]
            E[k]={a:b for a,b in E[k].items() if a!=y or a==''}
            if y=='': made=False
    missed,much,right,silent=effects.judge(E,may,seen); n['effects right']+=right; n['effects not said']+=silent; n['too much']+=len(much)
    for f,a,v in CALLS:
        d=S.get(f)
        if not d or not d['collected'] or d['unused'] is not None: continue
        if not d['returns']: bad.append((f,'returns',a,str(v)))
        for r in d['relations']:
            h=holds(r,a,v); n['relations checked']+=h is not None
            if h is False: bad.append((f,r,a,v[1]))
    return seed,rc,missed,bad[:3],n,total,made,o
def main():
    v=sys.argv[1:]; brk=v.pop(v.index('--break')+1) if '--break' in v else None; v=[x for x in v if x!='--break']; kind='big' if '--big' in v else 'small'; v=[x for x in v if x!='--big']
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(one,[(v[0],int(v[1])*1000000+i,kind,brk) for i in range(int(v[2]))],chunksize=4))
    if brk: M=[r for r in R if r[6]]; print(f'{brk}: spoiled in {len(M)} programs, found in {sum(bool(r[2] or r[3]) for r in M)}'); return
    n=sum((r[4] for r in R),collections.Counter()); T=collections.Counter()
    for r in R:
        if r[5]:
            for k in('calls','compared','answered','confirmed'): T[k]+=r[5][k]
            for k in('wrong','denied','stopped'):
                for x,y in r[5][k].items(): T[k+' '+x]+=y
    print(f'{len(R)} programs, accepted {sum(r[1]==0 for r in R)}, with a broken run {sum(r[7]!="fine" for r in R)} (accepted of these: {sum(r[7]!="fine" and r[1]==0 for r in R)}), no totals {sum(r[5] is None for r in R)}')
    print('against runs:',dict(n)); print('EFFECTS MISSED',sum(len(r[2]) for r in R),'RELATIONS BROKEN',sum(len(r[3]) for r in R)); print('its own comparison:',dict(T))
    for r in R:
        if r[2] or r[3]: print(r[0],r[2][:2],r[3][:2])
if __name__=='__main__': main()
