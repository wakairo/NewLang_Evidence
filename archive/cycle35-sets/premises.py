"""premises.py NEWLANGC NEVER DIR|LIST... [--every K] [--right]: does the audit name everything that a definition takes for granted (#2596, stage 1)?
Two questions, one for each kind of program.
1 lists   of the calls that calls.py sorts as `summary`: does the definition have a list (`assumed`), was every call asked (`by_premises`), and does every premise hold? What does not hold is told with its reason. A call whose premises all hold can still rest on a promise of a person (an assert, unchecked, C) further down: `relies_on` is followed to the end and those are counted apart.
2 misses  a refused program whose diagnosis lies INSIDE the body of a function that is called, though the audit checked that definition by itself and took it: the call broke something that the definition took for granted. Every call that the refusal came through (`passed` is false) must then say that a premise does not hold. One that says that all hold is a MISS, unless the conditions that the summary had before (an effect that meets a use, two names of one place) already open the body. Semantic diagnoses are told apart from those of precision and limits, which only say that a proof was not found.
Reads the sources for functions and calls itself (calls.py)."""
import sys,os,re,json,bisect,pathlib,collections
import calls as K
from concurrent.futures import ThreadPoolExecutor
import subprocess
def funcs(t):
    t=re.sub(r'//[^\n]*',lambda m:' '*len(m[0]),t); L=[0]+[m.end() for m in re.finditer('\n',t)]; return [(bisect.bisect_right(L,m.start()),m.start()-L[bisect.bisect_right(L,m.start())-1]+1,m[1]) for m in re.finditer(r'\bfn\s+([A-Za-z_]\w*)',t)]
def one(f):
    t=pathlib.Path(f).read_text(errors='replace'); p=subprocess.run([K.NEW,'--check',f],capture_output=True,text=True,timeout=120); m=re.search(r':(\d+):(\d+)-\S* error\((\w+)\)\[([A-Z0-9-]+)\]',p.stderr); N=collections.Counter(); ex=[]
    S=K.sites(t)
    if not S or p.returncode not in(0,3): return N,ex
    r=subprocess.run([K.NEW,'--audit-summaries',f],capture_output=True,text=True,timeout=300); J=[json.loads(x) for x in r.stdout.split('\n') if x[:1]=='{']; fn={l['function']:l for l in J if 'function' in l and 'SUMMARY-WRONG' not in l}; W={l['weakened']:l for l in J if 'weakened' in l}; I={}; C=collections.defaultdict(list)
    for l in J:
        if 'call' in l and l.get('place'): C[l['place']].append(l)
        if 'inside' in l and l.get('place') and 'passed' in l: I[l['place']]=l
    def vows(x,seen):   # the promises of people that x rests on, to the last function that it relies on
        if x in seen: return set()
        seen.add(x); l=fn.get(x,{}); v=set()
        for a in l.get('assumed') or []:
            for k,n in(('asserted:','an assert'),('promised: an unchecked','unchecked'),('promised: what a function of C','C'),('no name:','no name')):
                if a.startswith(k): v.add(n)
        for y in l.get('relies_on') or []: v|=vows(y,seen) if y in fn else {'a function without a line'}
        return v
    if p.returncode==0:
        for w in K.one(f)[2]:
            if w[2] in('UNKNOWN','symptom'): N['calls.py cannot say: '+w[3]]+=1; ex.append(('unknown',f,w))
            if w[2]!='summary': N['not by a summary']+=1; continue
            g=C.get(w[0],[]); q=[l for l in g if 'by_premises' in l]; no=sorted({x for l in q if l['by_premises'] for x in [l['by_premises']]})
            k='NO LIST' if 'assumed' not in fn.get(w[1],{}) else ('asked where the body of the caller was walked (stage 2)' if w[0] in I else 'NOT ASKED') if not q or len(q)<len(g) else ('held, and no promise below it' if not (v:=vows(w[1],set())) else 'held, resting on '+' + '.join(sorted(v))) if not no else 'not held: '+no[0]
            N['summary, '+k]+=1
            if k[:4]!='held': ex.append((k,f,w[0],w[1],[l.get('premises_not_held') for l in q][:1]))
        return N,ex
    if not m: N['refused, no place']+=1; return N,ex
    D=funcs(t); i=bisect.bisect_right([(a,b) for a,b,_ in D],(int(m[1]),int(m[2])))-1; F=D[i][2] if i>=0 else ''; kind='semantic' if m[3]=='semantic' else 'precision'
    into=collections.defaultdict(set)
    for a,b in S.values(): into[b].add(a)
    if F not in into: N[f'refused in a function that nobody calls ({kind})']+=1; return N,ex
    d=fn.get(F)
    if d is None or not d.get('collected') : N[f'refused in a called function, the definition is refused by itself or not read ({kind})']+=1; return N,ex
    up={F}; todo=[F]
    while todo:
        for a in into[todo.pop()]:
            if a not in up: up.add(a); todo.append(a)
    ls=[l for l in J if 'call' in l and l['from'] and l['call'] in up and l.get('passed') is False]   # the calls through which the refusal came
    OWN=('an effect meets what the caller still uses','two arguments can name the same storage')   # conditions of the summary itself, asked at every call already before stage 1
    if any(l.get('opened') in OWN for l in ls): N[f'refused in a called function, the conditions of the summary itself say so ({kind})']+=1
    elif ls and all(l.get('by_premises') for l in ls): N[f'refused in a called function, every such call says so ({kind})']+=1
    elif d.get('unused')=='its own check is refused' or any(W.get(x,{}).get('asks_more') for x in up): N[f'refused in a called function, the definition says so ({kind})']+=1
    elif not ls: N[f'refused in a called function, the audit ended before the call ({kind})']+=1; ex.append(('ended',f,F,m[4]))
    else: N[f'MISS ({kind}) {m[4]}']+=1; ex.append(('MISS '+kind,f,F,m[4]))
    return N,ex
if __name__=='__main__':
    A=sys.argv[1:]; every=1
    if '--every' in A: i=A.index('--every'); every=int(A[i+1]); del A[i:i+2]
    K.RIGHT='--right' in A; A=[a for a in A if a!='--right']; K.NEW,K.NEVER=map(os.path.abspath,A[:2])
    for d in A[2:]:
        F=([x for x in open(d).read().split('\n') if x] if os.path.isfile(d) else sorted(map(str,pathlib.Path(d).rglob('*.nl'))))[::every]; R=[*ThreadPoolExecutor(4).map(one,F)]; T=sum((n for n,_ in R),collections.Counter()); print(f'\n{d}: programs {len(F)}'); [print(f'  {n:6} {k}') for k,n in sorted(T.items())]
        seen=collections.Counter()
        for _,e in R:
            for x in e:
                k=x[0] if x[0][:4]!='MISS' else x[0]+x[3]; seen[k]+=1
                if seen[k]<3: print('   ',x)
