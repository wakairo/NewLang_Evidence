import json,glob,sys,collections
R={}
for p in sys.argv[1:]:
    for l in open(p):
        r=json.loads(l); R.setdefault(r['f'],{})[r['v']]=r
ix=dict(l.rstrip().split('\t') for l in open('/tmp/in.idx'))
nm=lambda f:ix.get(f.split('/')[-1][:-3],f)
T=[(f,x['old'],x['new']) for f,x in R.items() if len(x)==2]
ok=lambda r:r['rc']==0
print('n',len(T),'old ok',sum(ok(o) for _,o,_ in T),'new ok',sum(ok(n) for *_,n in T))
print('rc',collections.Counter((o['rc'],n['rc']) for _,o,n in T))
print('LOST'); [print(nm(f),o['t'],n) for f,o,n in T if ok(o) and not ok(n)]
G=[(nm(f),o['d']) for f,o,n in T if ok(n) and not ok(o)]
print('GAINED',len(G),collections.Counter(str(d[0][1]) if d else '-' for _,d in G).most_common(12))
B=[g for g in G if 'bad' in g[0].lower() or 'neg' in g[0].lower() or 'wrong' in g[0].lower() or 'refus' in g[0].lower()]
print('GAINED with bad name',len(B)); [print(' ',*b) for b in B[:40]]
for lab,c in(('accepted both',lambda o,n:ok(o) and ok(n)),('refused both',lambda o,n:o['rc']==3==n['rc'])):
    X=[(f,o,n) for f,o,n in T if c(o,n)]
    print(lab,len(X),'time',round(sum(o['t'] for _,o,_ in X)),round(sum(n['t'] for *_,n in X)),'maxt',max(o['t'] for _,o,_ in X),max(n['t'] for *_,n in X),'maxmb',max(o['mb'] for _,o,_ in X),max(n['mb'] for *_,n in X),'n>256MB & >2x',sum(n['mb']>256 and n['mb']>2*o['mb'] for _,o,n in X),'n>1024',sum(n['mb']>1024 for *_,n in X),'n>4s&>2x',sum(n['t']>4 and n['t']>2*o['t'] for _,o,n in X))
    for f,o,n in sorted(X,key=lambda z:-z[2]['mb'])[:6]: print('   ',nm(f),o['t'],o['mb'],'->',n['t'],n['mb'])
