import json,glob,statistics as S,collections,sys
R={}
for p in sys.argv[1:]:
    for l in open(p): r=json.loads(l); R.setdefault(r['f'],{})[r['v']]=r
T=[(f,x['old'],x['new']) for f,x in R.items() if len(x)==2]; print(len(T),collections.Counter((o['rc'],n['rc']) for _,o,n in T))
X=[(f,o,n) for f,o,n in T if n['rc']]
print('refused',len(X)); q=lambda L,p:sorted(L)[int(p*(len(L)-1))]
for k in('t','mb'):
    for v,i in(('old',1),('new',2)): L=[x[i][k] for x in X]; print(k,v,'med',q(L,.5),'p90',q(L,.9),'p95',q(L,.95),'max',max(L))
print('mb>256&>2x',sum(n['mb']>256 and n['mb']>2*o['mb'] for _,o,n in X),'mb>1024 old/new',sum(o['mb']>1024 for _,o,_ in X),sum(n['mb']>1024 for *_,n in X),'t>5 old/new',sum(o['t']>5 for _,o,_ in X),sum(n['t']>5 for *_,n in X))
print(collections.Counter(n['d'][0][1] if n['d'] else 'none' for *_,n in X).most_common(9))
for f,o,n in sorted(X,key=lambda z:-z[2]['mb'])[:14]: print(f.split('/')[-1],o['t'],o['mb'],o['d'],'->',n['rc'],n['t'],n['mb'],n['d'],n['e'][:60])
for f,o,n in T:
    if o['rc']==0 and n['rc']: print('LOST',f,n)
