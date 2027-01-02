import json,subprocess,collections,re
d=json.loads(subprocess.run(['ctest','--test-dir','/tmp/b/a','--show-only=json-v1'],capture_output=True,text=True).stdout)
P=collections.defaultdict(list)
for t in d['tests']:
    m=re.match(r'(.*)_part(\d+)(\.[a-z]+)$',t['name'])
    if m and any(p['name']=='ENVIRONMENT_MODIFICATION' for p in t['properties']): P[m[1]+m[3]].append(t['name'])
child={n:k for k,v in P.items() for n in v}
for path,asan,other in (('.github/ctest-shards/seconds.tsv',1,'0'),('ci/minimum/seconds.tsv',3,'-')):
    L=[l.split('\t') for l in open(path).read().splitlines()]
    have=collections.defaultdict(list)
    for c in L: have[child.get(c[0],c[0])].append(c[0])
    out=[]; k=0
    for c in L:
        if c[0] in child: 
            if len(have[child[c[0]]])==len(P[child[c[0]]])+1: out.append(c)
            continue
        if c[0] in P and len(have[c[0]])!=len(P[c[0]])+1 and c[asan] not in('-',''):
            v=f'{float(c[asan])*len(have[c[0]])/(len(P[c[0]])+1):.2f}'; c[asan]=v; out.append(c); k+=1
            for n in P[c[0]]:
                r=[n]+[other]*3; r[asan]=v; out.append(r)
        else: out.append(c)
    open(path,'w').write('\n'.join('\t'.join(c) for c in out)+'\n'); print(path,k)
