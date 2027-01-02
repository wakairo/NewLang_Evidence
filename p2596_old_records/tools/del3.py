import json,subprocess,re,os,collections
os.chdir('/tmp/w/o1'); W='/tmp/w/o1/'
S=subprocess.run(['git','ls-files'],capture_output=True,text=True).stdout.split('\n')[:-1]
U=set(json.load(open('/tmp/o/unused.json')))&set(S)
# what the build and every test really opened
opened=set(json.load(open('/tmp/o/acc2.json')))
for l in open('/tmp/o/ct.paths',errors='ignore'):
    p=os.path.normpath(l.strip())
    i=p.find('tests/')
    opened.add(p[len(W):] if p.startswith(W) else p[i:])
A=opened&U; print('opened though counted as unread',len(A),sorted(A)[:40])
pat=re.compile(r'tests/[\w./+-]+'); by=collections.defaultdict(list); stem=collections.defaultdict(list)
for f in U:
    by[f.split('/')[1]].append(f)
    if f.endswith('.py'): stem[os.path.basename(f)[:-3]].append(f)
keep={f:'opened' for f in A}; todo=[f for f in S if f not in U]+list(A)
code=('.py','.cmake','CMakeLists.txt','.sh','.yml','.yaml','.c','.h','.in')
while todo:
    new=[]
    for f in todo:
        if not f.endswith(code): continue
        try:t=open(f,errors='ignore').read()
        except Exception: continue
        hits={m.rstrip('./') for m in pat.findall(t)}&U
        w=set(re.findall(r'[\w.+-]+',t)); d=f.split('/')[1] if f.startswith('tests/') else None
        if d: hits|={u for u in by.get(d,()) if os.path.basename(u) in w}
        if f.endswith('.py'):
            for m in re.findall(r'^\s*(?:from|import)\s+([\w, ]+)',t,re.M):
                for x in re.split(r'[, ]+',m):
                    for u in stem.get(x,()):
                        if d and u.split('/')[1]==d or len(stem[x])==1: hits.add(u)
        for h in hits:
            if h not in keep: keep[h]=f; new.append(h)
    todo=new
for d in ('tests/p694/README.md','tests/p2476/specialized/README.md'): keep.setdefault(d,'a document in use')
D=sorted(U-set(keep)); print(len(U),'keep',len(keep),'delete',len(D),sum(os.path.getsize(f) for f in D)/1e6)
for k,v in sorted(keep.items()): print('  ',k,'<-',v)
open('/tmp/o/del3.txt','w').write('\n'.join(D)+'\n'); json.dump(keep,open('/tmp/o/keep3.json','w'))
