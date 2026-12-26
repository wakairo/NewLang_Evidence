import json,collections,re,hashlib
O=json.load(open('/tmp/s14/obs-old.json')); O2={x[0]:x for x in json.load(open('/tmp/s14/obs.json'))}
SEC=collections.defaultdict(float)
for l in open('/tmp/w/926f45df/ci/minimum/seconds.tsv').read().splitlines()[1:]:
    f=l.split('\t'); p=re.match(r'p\d{4}',f[0])
    if p and f[1] not in('','-'): SEC[p[0]]=max(SEC[p[0]],float(f[1]))
names=['5aaca26','dde9e8e','077e340','c28d308','4be6b58','fb4fdf46']
X=[(p,set(A)|set(B),n,r) for p,A,B,n,r in O]
X=[x for x in X if x[1]]
def pick(i,k,ref):
    G=collections.defaultdict(list)
    for x in sorted(X,key=lambda x:(x[2],x[0].split('/')[-1])):
        if x[3][i][0] in(0,3,4) and (x[3][i][0] or not ref):
            for t in x[1]:
                g=G[t,*x[3][i]]
                if len(g)<k: g.append(x)
    return {x[0]:x for v in G.values() for x in v}
def stat(S,i):
    c=[x for x in S if x[3][i]!=x[3][i+1]]; return len(c),{t for x in c for t in x[1]}
for i in range(5):
    a,T=stat(X,i); C=collections.Counter((x[3][i][0],x[3][i+1][0]) for x in X if x[3][i]!=x[3][i+1])
    out=[]
    for k,ref in ((1,True),(1,False),(2,True),(2,False)):
        S=pick(i,k,ref); n,t=stat(S.values(),i); out.append((k,'refused' if ref else 'all',len(S),n,len(t)))
    print(names[i],'->',names[i+1],'changed',a,dict(C),'tests',len(T),out)
