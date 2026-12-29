import json,re,collections
ix=dict(l.rstrip('\n').split('\t') for l in open('in.idx'));C=collections.Counter();seen=0
A={'INTEGER-ARITHMETIC-PRECISION','USIZE-ADDITION-PRECISION','USIZE-SUBTRACTION-PRECISION','USIZE-MULTIPLICATION-PRECISION'}
for l in open('reg.jsonl'):
    r=json.loads(l)
    if r['v']!='new' or not r['d'] or r['d'][0] not in A or 'r-originals' not in ix[r['h']]: continue
    m=re.search(r'nl:(\d+):(\d+)-',r['e']);L=open(f'in/{r["h"]}.nl',errors='replace').read().split('\n')[int(m[1])-1];op=L[int(m[2])-1]
    C[op,r['new']]+=1
    if not r['new'] and op in '+-*' and seen<8: seen+=1;print(ix[r['h']].split(':')[1],L.strip()[:140],m[2])
print(C)
