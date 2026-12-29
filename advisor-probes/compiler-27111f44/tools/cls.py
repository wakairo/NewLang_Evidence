import json,subprocess,collections,re
O=json.load(open('rel.json')); ix={n:h for h,n in (l.rstrip('\n').split('\t') for l in open('in.idx'))}
T=collections.Counter()
for n,rc,d,nf,sp in O:
    if rc!=0: continue
    b=[x for x in d if x[1]=='needs-body']
    if not b: continue
    f=f'in/{ix[n]}.nl'; src=open(f,errors='replace').read()
    p=subprocess.run(['/home/user/b-new/newlangc','--audit-summaries',f],capture_output=True,text=True,timeout=60)
    un={}
    for l in p.stdout.split('\n'):
        try: j=json.loads(l)
        except: continue
        if j.get('unused') and 'function' in j: un[j['function']]=j['unused']
    for x in b:
        m=re.search(r'fn '+re.escape(x[0])+r'\b.*?(?=\n(?:export\(c\) )?(?:fn|struct|sum|extern)\b|\Z)',src,re.S)
        body=m[0] if m else ''; calls={un[c] for c in re.findall(r'\b(\w+)\s*\(',body.split('{',1)[-1]) if c in un and c!=x[0]}
        k=(x[2],' / '.join(sorted(calls)) or '-'); T[k]+=1
        print(n.split(':')[1],x[0],*k)
for k,v in T.most_common(): print(v,k)
