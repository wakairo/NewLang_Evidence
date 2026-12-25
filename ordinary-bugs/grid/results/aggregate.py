"""表と4つの比べ方の集計。python3 -I aggregate.py <場所> hits.txt。<場所> に top/、small/、grid/ として3つの結果を展開しておく"""
import sys,json,re,hashlib,pathlib,collections,itertools
hit=set(open(sys.argv[2]).read().split());T=collections.defaultdict(lambda:[0,0]);X=collections.Counter();found=set()
def add(k,p,r):
    w=False
    for n,f in enumerate(r['findings'] or []):
        h=hashlib.sha256(f"{p.name}|{n}|grade".encode()).hexdigest()[:10]
        if h in hit: w=True;found.add(h)
    T[k][0]+=w;T[k][1]+=1
    if not w: X[k[0:4]]+=len(r['findings'] or [])
for p in pathlib.Path(sys.argv[1]+'/grid/runs').glob('*.json'):
    m,s,e,iv,_=p.stem.split('.');i,v=iv.split('-');r=json.loads(p.read_text());add((v,m,s,e,i),p,r)
assert found==hit,(hit-found)
for d,s in((sys.argv[1]+'/top','L'),(sys.argv[1]+'/small','M')):
    for p in pathlib.Path(d+'/runs').glob('*.json'):
        iv=p.stem.split('.')[0];i,v=iv.split('-')
        w= d.endswith('small') and p.stem=='A3-bug.3'
        for ss in ([s] if i!='B3' else ['L','M']):
            T[(v,'luna',ss,'none',i)][0]+=w;T[(v,'luna',ss,'none',i)][1]+=1
I='A1 A2 A3 B1 B2 B3'.split()
def miss(v,m,s,e,i):
    a=T.get((v,m,s,e,i))
    if (not a or a[1]==0) and i=='B3' and s=='L': a=T.get((v,m,'M',e,i))
    return None if not a or not a[1] else (a[1]-a[0],a[1])
cells=[('luna',s,e) for s in('L','M','F','M1','M2') for e in('none','low','medium','high','xhigh')]+[('sol','M','medium'),('sol','F','medium')]
def rate(m,s,e,i): a=miss('bug',m,s,e,i); return a and a[0]/a[1]
for v in('bug','fixed'):
    print('==',v,'miss' if v=='bug' else 'same-claim')
    for c in cells:
        r=[miss(v,*c,i) for i in I]
        if sum(x is not None for x in r)<6:continue
        k=sum(x[0] for x in r if x);n=sum(x[1] for x in r if x)
        if v=='bug':print(*c,'  '.join(f'{i}:{x[0]}/{x[1]}' for i,x in zip(I,r) if x),f'| {k}/{n} = {100*k/n:.0f}%  mem {sum(x[0] for x in r[:3])}/{sum(x[1] for x in r[:3])} res {sum(x[0] for x in r[3:])}/{sum(x[1] for x in r[3:])}')
        else:print(*c,f'{n-k}/{n}',{i:x[1]-x[0] for i,x in zip(I,r) if x and x[1]-x[0]})
def cmp(name,A,B):
    d=[100*(sum(rate(*c,i) for c in A)/len(A)-sum(rate(*c,i) for c in B)/len(B)) for i in I]
    print(name,[round(x) for x in d],'mean',round(sum(d)/6,1),'up',sum(x>0 for x in d),'down',sum(x<0 for x in d))
L='luna'
cmp('H1 none-medium',[(L,s,'none') for s in'LMF'],[(L,s,'medium') for s in'LMF'])
cmp('H2 L-F',[(L,'L',e) for e in('low','medium','high')],[(L,'F',e) for e in('low','medium','high')])
cmp('H3 M-M1',[(L,'M',e) for e in('none','medium')],[(L,'M1',e) for e in('none','medium')])
cmp('H4 M-M2',[(L,'M',e) for e in('none','medium')],[(L,'M2',e) for e in('none','medium')])
for s in 'LMF':cmp('x none-medium '+s,[(L,s,'none')],[(L,s,'medium')])
cmp('x M med-high',[(L,'M','medium')],[(L,'M','high')])
