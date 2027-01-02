"""diffm.py MUTANT...: where a mutant answers otherwise than the base"""
import sys,json,glob,subprocess,tempfile,re,os,collections
from concurrent.futures import ThreadPoolExecutor
L=[]
for f in '012': L+=json.load(open(f'/tmp/q/corp/{f}.json'))
L+=[('repo:'+os.path.basename(f),open(f).read()) for f in sorted(glob.glob('/tmp/q/corp/r/*.nl'))]
L+=[('mine:'+os.path.basename(f),open(f).read()) for f in sorted(glob.glob('/tmp/q/corp/mine/*.nl'))]
D=tempfile.mkdtemp(dir='/dev/shm'); F=[]
for i,(n,t) in enumerate(L):
    p=f'{D}/{i}.nl'; open(p,'w').write(t); F.append(p)
def ask(a):
    k,p=a
    try: r=subprocess.run(['/tmp/q/m/'+k,'--check',p],capture_output=True,text=True,timeout=40)
    except subprocess.TimeoutExpired: return 'TIMEOUT'
    if r.returncode==0: return ''
    m=re.search(r':(\d+:\d+)-.*?\[([A-Z0-9-]+)\]: (.*)',r.stderr)
    return list(m.groups()) if m else ['','CRASH%d'%r.returncode,'']
with ThreadPoolExecutor(4) as x:
    b='/tmp/q/corp/base.json'
    if os.path.exists(b) and len(json.load(open(b)))==len(F): base=[tuple(v) if v and v!='TIMEOUT' else v for v in json.load(open(b))]
    else: base=list(x.map(ask,[('base',p) for p in F])); json.dump(base,open(b,'w'))
    c=lambda v: 'ok' if v=='' else v if isinstance(v,str) else v[1]
    print('base',collections.Counter(c(v) for v in base).most_common(6))
    for k in sys.argv[1:]:
        new=list(x.map(ask,[(k,p) for p in F])); C=collections.defaultdict(list)
        for (n,t),u,v in zip(L,base,new):
            if c(u)!=c(v): C[c(u)+' -> '+c(v)].append((len(t),n))
        print('##',k,{q:(len(v),[n for _,n in sorted(v)[:4]]) for q,v in C.items()} or 'SAME',flush=True)
subprocess.run(['rm','-r',D])
