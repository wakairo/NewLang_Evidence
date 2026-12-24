from fz2 import *
def m(seed):
    src,bad=G(seed).build()
    if bad: return None
    r=random.Random(seed); L=src.split('\n'); i0=next(i for i,l in enumerate(L) if l.startswith('fn main'))
    idx=[i for i in range(i0,len(L)) if re.search(r'= drop\(|erase_slot<Node>\(e\d+\)\)',L[i])]
    fr=[i for i in idx if not L[i].startswith('if')]
    if len(fr)<2: return None
    k=r.choice(('dup','swap','forget','final','domdrop','rename')); i,j=r.sample(fr,2); M=L[:]
    own=lambda l: re.search(r'deallocate\((\w+),|drop\(\w+, \w+, (\w+)\)',l); g=lambda l:[x for x in own(l).groups() if x][0]
    if k=='swap':
        a,b=g(L[i]),g(L[j]); M[i]=re.sub(rf'\b{a}\b',b,L[i]); M[j]=re.sub(rf'\b{b}\b',a,L[j])
    elif k=='dup':
        a,b=g(L[i]),g(L[j]); M[max(i,j)]=re.sub(rf'\b{g(L[max(i,j)])}\b',g(L[min(i,j)]),L[max(i,j)])
    elif k=='forget':
        x=re.match(r'let (life\d+) = drop\((\w+),',L[i])
        M[i]=f'let {x.group(1)} = {x.group(2)};' if x else ''
    elif k=='final': M=[re.sub(r'^finalize_domain\((\w+)\)$','unit',l) for l in M]
    elif k=='domdrop': M.insert(max(fr)+1,'let extra = lifetime_domain();')
    elif k=='rename':
        M=[l.replace('deallocate(o, erase_slot<Node>(em)); l }','deallocate(o, erase_slot<Node>(em)); lifetime_domain() }') for l in M]
        if not any('= drop(' in l for l in L): return None
    s='\n'.join(M)
    if s==src: return None
    p=f'/tmp/w/r/m{seed}.nl'; open(p,'w').write(s); q=run([F,'--check',p]); 
    if q.returncode: os.remove(p)
    c=re.search(r'\[([\w-]+)\]',q.stderr)
    return seed,k,q.returncode,c.group(1) if c else ''
with cf.ProcessPoolExecutor(4) as ex: R=[x for x in ex.map(m,range(50000,53500),chunksize=16) if x]
for k,v in sorted(collections.Counter(x[1:] for x in R).items()): print(v,*k)
print([x[0] for x in R if x[2]==0][:10])
