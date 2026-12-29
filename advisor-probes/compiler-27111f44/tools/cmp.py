import json,collections
ix=dict(l.rstrip('\n').split('\t') for l in open('in.idx')); a=collections.defaultdict(dict)
for l in open('reg.jsonl'):
    try: r=json.loads(l)
    except: continue
    a[r['h']][r['v']]=r
a={k:v for k,v in a.items() if len(v)==2}
print(len(a),collections.Counter((str(x['old']['rc']),str(x['new']['rc'])) for x in a.values()),'time',round(sum(x['old']['t'] for x in a.values())),round(sum(x['new']['t'] for x in a.values())))
dc=[]
for h,x in a.items():
    o,n=x['old'],x['new']
    if o['rc']!=n['rc']: print(ix[h],o['rc'],o['d'],'->',n['rc'],n['d'])
    elif o['d']!=n['d']: dc.append((ix[h],o['d'],n['d']))
print('diag',len(dc),dc[:5])
A={'INTEGER-ARITHMETIC-PRECISION','USIZE-ADDITION-PRECISION','USIZE-SUBTRACTION-PRECISION','USIZE-MULTIPLICATION-PRECISION'}
for sel in('','r-originals'):
    H=[(h,x['new']) for h,x in a.items() if x['new']['d'] and x['new']['d'][0] in A and sel in ix[h]]
    print(sel or 'all',len(H),'old form',sum(r['old'] for _,r in H),'range',sum(r['new'] for _,r in H),'any',sum(r['old'] or r['new'] for _,r in H))
    for h,r in [q for q in H if not(q[1]['old'] or q[1]['new'])][:4]: print('  none:',ix[h],r['e'][:300])
