"""CALLS=(directory of Track T's calls.py) premise_lists.py NEWLANGC NEVER LIST EVERY: of the calls that calls.py sorts as `summary`, how many have a list of premises, and do all hold."""
import sys,json,collections,subprocess,pathlib,os
sys.path.insert(0,os.environ['CALLS']); import calls as K
K.NEW,K.NEVER=sys.argv[1:3]; K.RIGHT=False
from concurrent.futures import ThreadPoolExecutor
F=[x for x in open(sys.argv[3]).read().split('\n') if x][::int(sys.argv[4])]
def one(f):
    _,k,W,extra,dis,note=K.one(f); T=collections.Counter(w[2] for w in W); N=collections.Counter(); ex=[]
    if not any(w[2]=='summary' for w in W): return T,N,ex,[(f,w) for w in W if w[2] in('UNKNOWN','symptom')]
    _,o,_=K.run(K.NEW,['--audit-summaries'],f); L=[json.loads(x) for x in o.split('\n') if x.startswith('{')]
    fn={l['function']:l for l in L if 'function' in l}; at=collections.defaultdict(list)
    for l in L:
        if 'call' in l and l.get('place'): at[l['place']].append(l)
    def vouched(n):
        seen=set(); todo=[n]
        while todo:
            x=todo.pop()
            if x in seen: continue
            seen.add(x); todo+=fn.get(x,{}).get('relies_on',[])
        return any(a.startswith(('promised','asserted','no name: a cycle')) for x in seen for a in fn.get(x,{}).get('assumed',[]))
    for p,callee,c,why in W:
        if c!='summary': continue
        g=[l for l in at.get(p,[]) if 'by_premises' in l]
        r='no line of the function' if callee not in fn else 'no list in the definition' if 'assumed' not in fn[callee] else 'no answer at the call' if not g else ('all held, and a person vouches for something below' if vouched(callee) else 'all held') if all(not l.get('premises_not_held') for l in g) else 'some not held'
        N[r+(' ['+(why or '-')[:40]+']' if r[:8]!='all held' else '')]+=1
        if r[:8]!='all held': ex.append((f,p,callee,r,[l.get('premises_not_held') for l in g][:1]))
    return T,N,ex,[(f,w) for w in W if w[2] in('UNKNOWN','symptom')]
T=collections.Counter();N=collections.Counter();E=[];U=[]
for a,b,c,d in ThreadPoolExecutor(2).map(one,F): T+=a;N+=b;E+=c;U+=d
print(len(F),dict(T));print(dict(N));print(*E[:6],sep='\n');print('unknown:',*U[:6],sep='\n')
