import json,collections
ix=dict(l.rstrip('\n').split('\t') for l in open('in.idx')); a=collections.defaultdict(dict)
for l in open('reg.jsonl'): r=json.loads(l); a[r['f']][r['v']]=r
print(len(a),collections.Counter((str(x['old']['rc']),str(x['new']['rc'])) for x in a.values()), 'time',round(sum(x['old']['t'] for x in a.values())),round(sum(x['new']['t'] for x in a.values())))
dc=0
for f,x in a.items():
  o,n=x['old'],x['new']
  if o['rc']!=n['rc']: print(ix[f[10:-3]],o['rc'],o['d'],'->',n['rc'],n['d'])
  elif o['d']!=n['d']: dc+=1; dc<6 and print('DIAG',ix[f[10:-3]],o['d'],n['d'])
print('diag changed',dc)
A={'INTEGER-ARITHMETIC-PRECISION','USIZE-ADDITION-PRECISION','USIZE-SUBTRACTION-PRECISION','USIZE-MULTIPLICATION-PRECISION'}
for sel in('all','r-originals'):
  h=[x['new'] for f,x in a.items() if x['new']['d'] and x['new']['d'][0][-1] in A and (sel=='all' or sel in ix[f[10:-3]])]
  print(sel,'arith refusals',len(h),'with hint',sum(r['hint'] for r in h))
sl=sorted(((x['new']['t'],x['old']['t'],ix[f[10:-3]]) for f,x in a.items()),reverse=True)[:6]; print(*sl,sep='\n')
