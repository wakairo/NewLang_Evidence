import sys,re,random,os,collections
sys.path.insert(0,'/home/user/w/d18'); import more,real
W='/home/user/w/wt_a/'
def sub(rx,rep,flags=0):
    R=re.compile(rx,flags)
    def g(b,rng):
        ms=[m for m in R.finditer(b)]
        if not ms: return None
        m=rng.choice(ms); t=rep(m,rng) if callable(rep) else m.expand(rep)
        return m.start(),m.end(),t
    return g
def typo(m,rng):
    w=m[2]; i=rng.randrange(1,len(w)-1); return m[1]+w[:i]+w[i+1:i+2]+w[i:i+1]+w[i+2:]+m[3]
K={ # fixable
'noelse':sub(rb'\s*else \{ unit \}',b''),
'nobrace':sub(rb'\{ (\w+ [-+*/%] \w+(?:\(\d+\))?) \}(?= [-+*/%<>=!])',rb'\1'),
'paren':sub(rb'(?<=let )(\w+) = (\w+ [-+*/<>%] \w+(?:\(\d+\))?);',rb'\1 = (\2);'),
'nosemi':sub(rb';(?=\s*\n\s*(?:let|if|loop|match|store))',b''),
'lit':sub(rb'(?<=[<>=+-] )(?:usize|u8|i32|u32|u64)\((\d+)\)',rb'\1'),
'dot':sub(rb'(\w)@(\w)',rb'\1.\2'),
'mut':sub(rb'let (\w+) =',rb'let mut \1 ='),
'annot':sub(rb'let (\w+) =',rb'let \1: usize ='),
'none':sub(rb'Option<[\w<>]+>::(None|Some)',rb'\1'),
'typo':sub(rb'([(=,] ?)([a-z]\w{3,})([;,)])',typo),
'bareret':sub(rb'return unit;',b'return;'),
'ifpar':sub(rb'if \(([^()]*(?:\([^()]*\))?[^()]*)\) \{',rb'if \1 {'),
'eqtrue':sub(rb'if \((\w+)\)',rb'if (\1 == true)'),
# not repairable
'arity':sub(rb'(?<=[=;{] )([a-z]\w*)\((\w+)\)',rb'\1(\2, \2)'),
'far':sub(rb'(?<=[-+<=] )([a-z]\w*)(?=[;, )])',b'qqzzyyxx'),
'type':sub(rb'usize\((\d)\)',rb'u8(\1)'),
'assign':sub(rb'(let (\w+) = [^;{}]*;)',rb'\1 \2 = \2;'),
'while':sub(rb'(let (\w+) = [^;{}]*;)',rb'\1 while (true) { unit };'),
'callee':sub(rb'(?<=[=;{] )([a-z]\w*)\(',b'zzunknown('),
}
def go(seed,limit=5,fixonly=False):
    rng=random.Random(seed); pool=open('/home/user/w/d18/pool.txt').read().split()
    by=collections.defaultdict(list)
    for p in pool: by[p.split('/')[1]].append(p)
    p=rng.choice(by[rng.choice(sorted(by))]); b=open(W+p,'rb').read()
    k=rng.randint(2,6); ed=[]; ks=sorted(K)
    for _ in range(60):
        if len(ed)==k: break
        n=rng.choice(ks); e=K[n](b,rng)
        if not e or b[e[0]:e[1]]==e[2]: continue
        ln=b[:e[0]].count(b'\n')
        if any(abs(ln-x[3])<1 or not(e[1]<=x[0] or e[0]>=x[1]) for x in ed): continue
        r=more.check(b[:e[0]]+e[2]+b[e[1]:])
        if not r or r[0]=='?': continue
        ed.append((*e,ln,n,r))
    if len(ed)<2: return None
    ed.sort(key=lambda x:x[0]); m=b; 
    for e in reversed(ed): m=m[:e[0]]+e[2]+m[e[1]:]
    # truth position in m
    T=[]
    for e in ed:
        code,cat,a,z,_=e[5]
        # position in single mutant -> original -> m
        def back(x):
            if x<=e[0]: o=x
            elif x<e[0]+len(e[2]): return sum(len(f[2])-(f[1]-f[0]) for f in ed if f[0]<e[0])+x
            else: o=x-len(e[2])+(e[1]-e[0])
            return o+sum(len(f[2])-(f[1]-f[0]) for f in ed if f[1]<=o)
        T.append((e[4],code,back(a),m[:back(a)].count(b'\n')+1))
    c0=more.n[0]; out,cb=real.run(m); calls=more.n[0]-c0
    hit=[any(d['line']==t[3] and (d['code']==t[1] or abs(d['at']-t[2])<12) for d in out) for t in T]
    lines={t[3] for t in T}
    extra=[d for d in out if d['line'] not in lines]
    return p,m,T,hit,out,extra,calls,cb
if __name__=='__main__':
    from multiprocessing import Pool
    a,z=int(sys.argv[1]),int(sys.argv[2])
    with Pool(4) as P: R=[r for r in P.map(go,range(a,z),8) if r]
    tot=collections.Counter(); ok=collections.Counter(); ex=collections.Counter(); nd=0; first=0;ass=0;exa=0; miss=[]
    for i,(p,m,T,hit,out,extra,calls,cb) in enumerate(R):
        for t,h in zip(T,hit): tot[t[0]]+=1; ok[t[0]]+=h
        nd+=len(out); 
        for d in extra: ex[d['code']+('*' if d.get('assumed') else '')]+=1
    N=sum(tot.values())
    print(len(R),'programs',N,'errors; found',sum(ok.values()),'%.0f%%'%(100*sum(ok.values())/N),'one-at-a-time would be %.0f%%'%(100*len(R)/N),'| diagnostics',nd,'extra',sum(ex.values()),'%.0f%%'%(100*sum(ex.values())/nd),'| calls avg %.1f max %d'%(sum(r[6] for r in R)/len(R),max(r[6] for r in R)))
    for k in sorted(tot): print('  %-8s %d/%d'%(k,ok[k],tot[k]))
    print(ex.most_common())
