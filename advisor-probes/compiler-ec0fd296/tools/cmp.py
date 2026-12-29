import json,collections
ix=dict(l.rstrip().split('\t') for l in open('/tmp/in.idx'))
a={}
for p in('reg.jsonl','regp.jsonl'):
  for l in open(p):
    r=json.loads(l); a.setdefault(r['f'],{})[r['v']]=r
print(collections.Counter((x['new']['rc'],x['proto']['rc']) for x in a.values()),sum(x['new']['t'] for x in a.values()),sum(x['proto']['t'] for x in a.values()))
for f,x in a.items():
  if x['new']['rc']!=x['proto']['rc'] or [d[1] for d in x['new']['d']]!=[d[1] for d in x['proto']['d']]: print(ix[f.split('/')[-1][:-3]],x['new']['rc'],x['new']['d'],'->',x['proto']['rc'],x['proto']['d'])
b=collections.defaultdict(dict)
for l in open('r40p.jsonl'):
  r=json.loads(l); b[r['v']][r['f']]=r
for v,x in b.items(): print(v,sum(r['rc']==0 for r in x.values()),[f for f,r in x.items() if (r['rc']==0)==('/bad/' in f)],round(sum(r['t'] for r in x.values()),1),max(r['mb'] for r in x.values()),sorted((r['t'],f) for f,r in x.items())[-3:])
