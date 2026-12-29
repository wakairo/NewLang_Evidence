import json,subprocess,collections,re
O=json.load(open('rel.json')); ix={n:h for h,n in (l.rstrip('\n').split('\t') for l in open('in.idx'))}
R=collections.Counter();S=0;P=collections.Counter()
for n,rc,d,nf,sp in O:
    if rc!=0: continue
    b=[x for x in d if x[1]=='needs-body']
    if not b: continue
    S+=1
    for x in b: P[x[2]]+=1
    p=subprocess.run(['/home/user/b-new/newlangc','--audit-summaries',f'in/{ix[n]}.nl'],capture_output=True,text=True,timeout=60)
    s=set()
    for l in p.stdout.split('\n'):
        for m in re.findall(r'"(?:unused|why|reason|note)":\s*"([^"]+)"',l): s.add(m)
    R.update(s)
    if S==1: print(p.stdout[:700])
    print(n.split(':')[1],[(x[0],x[2][:22]) for x in b][:4],s if len(s)<5 else len(s))
print(S,P,R.most_common(12))
