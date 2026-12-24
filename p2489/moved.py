"""Compare { a: zz_a } on NEW with { a } followed by let zz_a = a; on BASE."""
import sys,re,collections
import meta
from concurrent.futures import ThreadPoolExecutor
def moved(b):
    r=meta.rewrite(b,'ren')
    if r is None: return None
    t=meta.toks(r); out=[]; i=0
    # each pattern: field ':' zz_field -> field; after its ';' add the moves
    pat=re.compile(rb'(let\s+\w+\s*(?:<[^>]*>)?\s*\{)((?:\s*\w+\s*:\s*zz_\w+\s*,?)+)(\s*\})')
    s=r; pos=0; res=b''
    while True:
        m=pat.search(s,pos)
        if not m: return res+s[pos:]
        names=re.findall(rb'(\w+)\s*:\s*(zz_\w+)',m[2])
        k=m.end(); d=0
        while not (s[k:k+1]==b';' and d==0):
            d+=(s[k:k+1] in(b'{',b'(',b'['))-(s[k:k+1] in(b'}',b')',b']')); k+=1
        # initializer may contain patterns itself: leave those renamed
        res+=s[pos:m.start()]+m[1]+b', '.join(a for a,_ in names)+m[3]+s[m.end():k+1]+b''.join(b' let '+z+b' = '+a+b';' for a,z in names)
        pos=k+1
def one(p):
    b=open(p,'rb').read(); m=moved(b)
    if m is None: return
    return p,meta.res(base,m),meta.res(new,meta.rewrite(b,'ren'))
base,new=sys.argv[1:3]; c=collections.Counter()
for r in ThreadPoolExecutor(3).map(one,sys.stdin.read().split()):
    if r is None: continue
    p,m,n=r; k=(m[0],n[0],'same' if m[1]==n[1] else f'{m[1]}|{n[1]}'); c[k]+=1
    if (m[0]==0)!=(n[0]==0) and c[k]<=4: print(p,m[:2],n[:2])
for k,v in c.most_common(): print(v,k)
