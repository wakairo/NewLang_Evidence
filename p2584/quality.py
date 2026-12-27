# for repairable mutants: does the first suggested text stand in the original?
import multi,real,re,random,collections
from multiprocessing import Pool
FX='noelse nobrace paren nosemi lit dot mut annot none typo bareret ifpar eqtrue'.split()
def g(seed):
    rng=random.Random(seed); pool=open('pool.txt').read().split(); b=open(multi.W+rng.choice(pool),'rb').read()
    n=rng.choice(FX); e=multi.K[n](b,rng)
    if not e or b[e[0]:e[1]]==e[2]: return
    m=b[:e[0]]+e[2]+b[e[1]:]
    if not multi.more.check(m): return
    o,_=real.run(m); t=o[0]['tail']; q=re.search(r'fix: (?:write|insert) `(.*?)`',t)
    sp=lambda x: re.sub(r'\s','',x)
    good=bool(q and sp(q[1]) in sp(b.decode()))
    return n,good,len(o),t.strip()[:300],m.split(b'\n')[o[0]['line']-1].decode().strip()[:120],o[0]['code'],b[:e[0]].count(b'\n')+1==o[0]['line']
if __name__=='__main__':
    with Pool(4) as P: R=[x for x in P.map(g,range(1500),16) if x]
    T=collections.Counter(r[0] for r in R); G=collections.Counter(r[0] for r in R if r[1]); O=collections.Counter(r[0] for r in R if r[2]==1)
    for k in T: print(k,T[k],'text from the original',G[k],'nothing else reported',O[k])
    s=collections.Counter()
    for r in R:
        if (not r[1] or r[2]>1) and s[r[0]]<3: s[r[0]]+=1; print(r[0],r[5],r[2],'|',r[4],'|',r[3])
