import json,collections
ix=dict(l.rstrip('\n').split('\t') for l in open('/tmp/w/in.idx'));a=collections.defaultdict(dict)
for l in open('/tmp/w/reg.jsonl'):
    try:r=json.loads(l)
    except: continue
    a[r['h']][r['v']]=r
a={k:v for k,v in a.items() if len(v)==2}
print(len(a),collections.Counter((str(x['old']['rc']),str(x['new']['rc'])) for x in a.values()),[round(sum(x[v]['t'] for x in a.values())) for v in('old','new')])
for h,x in a.items():
    if x['old']['rc']!=x['new']['rc']: print(ix[h][-110:],x['old']['rc'],x['old']['d'],'->',x['new']['rc'],x['new']['d'])
print(collections.Counter((str(x['old']['d']),str(x['new']['d'])) for x in a.values() if x['old']['rc']==x['new']['rc'] and x['old']['d']!=x['new']['d']).most_common(12))
def note(e):
    L=e.split('\n'); i=next((i for i,l in enumerate(L) if 'error(' in l),None)
    return i is not None and any('note:' in l and 'not checked further' not in l for l in L[i+1:i+4])
R=[(h,x) for h,x in a.items() if 'r-originals' in ix[h] and x['new']['rc'] not in(0,'TO')]
print('R refused',len(R),'note old',sum(note(x['old']['e']) for h,x in R),'new',sum(note(x['new']['e']) for h,x in R))
print('none:',collections.Counter(tuple(x['new']['d']) for h,x in R if not note(x['new']['e'])).most_common(25))
G=[(h,x) for h,x in R if '/bad' not in ix[h] and ':bad' not in ix[h]]
print('not bad/',len(G),sum(note(x['new']['e']) for h,x in G)); print(collections.Counter(tuple(x['new']['d']) for h,x in G if not note(x['new']['e'])).most_common(20))
