import json,sys,collections
state=sys.argv[1]; sys.argv=['x',state,'','']
import cause as C, fuzz56 as F
from cause import walk,edit,chk
R=json.load(open(f'cause-{state}.json')); G=collections.defaultdict(list)
for r in R:
    if r[1] in('emit',): continue
    G[(r[4],r[1],'+'.join(sorted(set(r[3]))))].append(r[0])
def st(p,dom):
    try: return chk(F.emit(p,dom,{}))
    except (KeyError,IndexError): return None
for g,S in sorted(G.items()):
    S=sorted(S,key=lambda s:len(list(walk(F.make(int(s))[0]))))[:3]
    for s in S:
        prog,dom=F.make(int(s)); want=st(prog,dom); kinds=bool(F.oracle(prog,dom))
        go=True
        while go:
            go=False
            for p,x in list(walk(prog)):
                if x[0]=='free' and x[1]>=3: continue
                alts=[lambda s:[]]+([lambda s:list(s[2]),lambda s:list(s[3])] if x[0]=='if' else [])
                for a in alts:
                    try: q=edit(prog,p,a); ok=st(q,dom)==want and bool(F.oracle(q,dom))==kinds
                    except Exception: ok=False
                    if ok: prog=q; go=True; break
                if go: break
        n=len(list(walk(prog))); print(state,g,s,'statements',n,[x if x[0] not in('if','alloc') else x for x in prog])
        open(f'small/{state}-{s}.nl','w').write(F.emit(prog,dom,{}))
