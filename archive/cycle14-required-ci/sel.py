import json,collections,random,hashlib,re
O=json.load(open('/tmp/s14/obs.json'))
T18=set(re.findall(r'p\d{4}',open('/tmp/w/T18').read()))
# old inputs only from A for the 18; from B for the others
X=[]
for path,A,B,n,r in O:
    ts=set(A)|{t for t in B if t not in T18}
    if ts and r[0][0] in (0,3,4): X.append((path,ts,n,r))
ch=[x for x in X if x[3][0]!=x[3][1]]
print(len(X),'changed',len(ch),collections.Counter((x[3][0][0],x[3][1][0]) for x in ch))
hit18=collections.Counter(t for x in ch for t in x[1]&T18); print('18 tests with a changed verdict or code',len(hit18),dict(hit18)); print('without',T18-set(hit18))
other=collections.Counter(t for x in ch for t in x[1]-T18); print('other tests with changes',dict(other))
print(collections.Counter(tuple(x[3][0]) for x in X if x[3][0][0]).most_common(12), len({tuple(x[3][0]) for x in X}))
def h(x): return hashlib.sha256(open(x[0],'rb').read()).hexdigest()
def pick(key,k,only=None,order=lambda x:(x[2],h(x))):
    G=collections.defaultdict(list)
    for x in sorted(X,key=order):
        if only and not only(x): continue
        for g in key(x):
            if len(G[g])<k: G[g].append(x)
    return {x[0]:x for v in G.values() for x in v}.values()
ref=lambda x:x[3][0][0]!=0
S={'every refused':[x for x in X if ref(x)]}
for k in (1,2,3,5):
    S[f'{k} per code, refused']=pick(lambda x:[tuple(x[3][0])],k,ref)
    S[f'{k} per test and code, refused']=pick(lambda x:[(t,*x[3][0]) for t in x[1]],k,ref)
    S[f'{k} per test and code, also accepted']=pick(lambda x:[(t,*x[3][0]) for t in x[1]],k)
for n,s in S.items():
    c=[x for x in s if x[3][0]!=x[3][1]]
    print(f'{n:45} {len(s):5} inputs {sum(x[2] for x in s)/1e3:7.0f} KB  changed {len(c):3}  of the 18: {len({t for x in c for t in x[1]&T18}):2}')
print()
SEC=collections.defaultdict(float)
for l in open('/tmp/w/926f45df/ci/minimum/seconds.tsv').read().splitlines()[1:]:
    f=l.split('\t'); p=re.match(r'p\d{4}',f[0])
    if p and f[1] not in('','-'): SEC[p[0]]=max(SEC[p[0]],float(f[1]))
slow={t for x in X for t in x[1] if SEC.get(t,0)>=.2 }
print('test numbers',len({t for x in X for t in x[1]}),'not run in a PR',len(slow))
Y=X
for nm,only in (('refused',ref),('also accepted',lambda x:True)):
  for k in (1,2):
    G=collections.defaultdict(list)
    for x in sorted(Y,key=lambda x:(x[2],h(x))):
        if only(x):
            for t in x[1]&slow:
                if len(G[t,*x[3][0]])<k: G[t,*x[3][0]].append(x)
    s=list({x[0]:x for v in G.values() for x in v}.values()); c=[x for x in s if x[3][0]!=x[3][1]]
    print(nm,k,len(s),sum(x[2] for x in s),'changed',len(c),'of 18',sorted({t for x in c for t in x[1]&T18}))
    json.dump([(x[0],sorted(x[1]&slow)[0]) for x in s],open(f'/tmp/s14/sel-{nm.split()[-1]}-{k}.json','w'))
