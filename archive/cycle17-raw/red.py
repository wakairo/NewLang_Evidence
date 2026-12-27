"""red.py NEWLANGC KIND SEED N: smallest right programs with KIND = internal, or called (definition accepted, a call with constants refused)."""
import sys,random,copy,re,subprocess,collections
from rawrand import make,mutate,judge,text,check
KIND,seed,n=sys.argv[2],sys.argv[3],int(sys.argv[4])
def called(p,w):
    s=text(p); N=p['N']; i=0; L=[]
    for a in range(N+2):
        for b in range(N+2):
            for c in ('false','true'): L.append((a,b,c))
    for a,b,c in L:
        if 'accepted'!=(r:=check(s+f'fn main() -> unit {{ let r = f(usize({a}), usize({b}), {c}); unit }}\n')) and (KIND=='called' or 'INTERNAL' in r): return r,(a,b,c)
def bad(p):
    w=judge(p)
    if w is None: return None
    r=check(text(p))
    if KIND=='internal': return r if 'INTERNAL' in r or 'CRASH' in r else None
    return called(p,w) if r=='accepted' else None
def smaller(p):
    def paths(st,pre):
        for i,x in enumerate(st):
            yield pre+[i]
            if x[0]=='I': yield from paths(x[2],pre+[i,2]); yield from paths(x[3],pre+[i,3])
            if x[0]=='L': yield from paths(x[3],pre+[i,3])
    for j in range(len(p['phases'])):
        if len(p['phases'])>1: q=copy.deepcopy(p); del q['phases'][j]; yield q
        for path in list(paths(p['phases'][j][1],[])):
            q=copy.deepcopy(p); o=q['phases'][j][1]
            for k in path[:-1]: o=o[k]
            x=o.pop(path[-1]); yield q
            for sub in ([2,3] if x[0]=='I' else [3] if x[0]=='L' else []):
                q2=copy.deepcopy(q); o2=q2['phases'][j][1]
                for k in path[:-1]: o2=o2[k]
                o2[path[-1]:path[-1]]=copy.deepcopy(x[sub]); yield q2
    if len(p['S'])>1 and "'t'" not in str(p['phases']): q=copy.deepcopy(p); q['S']=['s']; yield q
seen=collections.Counter()
for i in range(n):
    R=random.Random(f'{seed}/{i}'); p=make(R)
    for _ in range(60):
        if judge(p) is not None: break
        p=make(R)
    b=bad(p)
    if not b: continue
    go=True
    while go:
        go=False
        for q in smaller(p):
            try: c=bad(q)
            except (NameError,KeyError): c=None
            if c and str(c[0] if KIND!='internal' else c)==str(b[0] if KIND!='internal' else b): p,b,go=q,c,True; break
    seen[str(b[0]) if KIND!='internal' else b]+=1
    print(b,p,flush=True)
print(seen)
