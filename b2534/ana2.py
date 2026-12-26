import json
L=lambda n:[json.loads(l) for l in open(f'/tmp/w/{n}.jsonl')]
A,M,B,C=L('all1'),L('all3'),L('lim500'),L('lim500m'); f=2.327e9
print('most states of a found proof [plain join ask strict contra, loop ...]',[max(d['most_found'][i] for d in A) for i in range(8)],'over 1000',sum(sum(d['found_over']) for d in A))
import collections
h=collections.Counter()
for d in A: h[min(10**len(str(max(d['most_found']))),10**6)]+=1
print(h)
for d in sorted(A,key=lambda d:-max(d['most_found']))[:8]: print(d['set'],d['id'],d['ok'],d['most_found'],d['code'])
def pct(v,p): v=sorted(v); return v[min(len(v)-1,int(len(v)*p))]
for n,X in (('main',A),('memo',M),('limit 500',B),('limit 500 + memo',C)):
    print(n,'changed',sum(a['err']!=x['err'] or a['ok']!=x['ok'] for a,x in zip(A,X)),*(f"{'ok' if ok else 'ref'} sum {sum(v):.0f} med {pct(v,.5):.3f} p95 {pct(v,.95):.3f} p99 {pct(v,.99):.3f} max {max(v):.2f}" for ok in (True,False) for v in [[x['total']/f for x in X if x['ok']==ok]]))
