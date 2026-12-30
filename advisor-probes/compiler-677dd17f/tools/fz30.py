import random,subprocess,re,os,glob,collections,sys
from concurrent.futures import ThreadPoolExecutor
random.seed(int(sys.argv[1])); N=int(sys.argv[2])
S=[open(f).read() for f in sorted(glob.glob('/tmp/w/new/tests/p2557/holding/*.nl'))+sorted(glob.glob('/tmp/w/h30/own/*.nl'))+sorted(glob.glob('/tmp/w/g30/*.nl'))*2]
def mut(s):
    for _ in range(random.choice([1,1,2])):
        L=s.replace('; ',';\n').split('\n'); k=random.random(); i=random.randrange(len(L))
        if k<.3: del L[i]
        elif k<.45: L.insert(random.randrange(len(L)),L[i])
        elif k<.6:
            j=random.randrange(len(L)); L[i],L[j]=L[j],L[i]
        else:
            if random.random()<.3 and re.search(r'\((\d+)\)',s):
                m=random.choice(list(re.finditer(r'\((\d+)\)',s))); s=s[:m.start()]+'(%d)'%random.choice([0,1,2,3,4,5,6,7,8,9,16])+s[m.end():]; continue
            ids=[m for m in re.finditer(r'\b[a-z_]\w*\b|&&|\|\||<=|<',s)]
            if len(ids)<2: continue
            a,b=random.choice(ids),random.choice(ids)
            s=s[:a.start()]+b[0]+s[a.end():]; continue
        s='\n'.join(L)
    return s
def one(a):
    try: return one_(a)
    except subprocess.TimeoutExpired: return 'TIMEOUT',str(a[0])
def one_(a):
    n,s=a; f=f'/tmp/w/fz/{sys.argv[1]}_{n}'; open(f+'.nl','w').write(s)
    p=subprocess.run(['/tmp/w/b-new/newlangc','--check',f+'.nl'],capture_output=True,text=True,timeout=60)
    if p.returncode==0:
        q=subprocess.run(['/tmp/w/b-new/newlangc','--emit-c17-to',f+'.c',f+'.nl'],capture_output=True,text=True)
        if q.returncode: return 'C17 refused '+re.findall(r'\[([A-Z0-9-]+)\]',q.stderr)[0],f
        if subprocess.run(['gcc-14','-std=c17','-O1','-fsanitize=address,undefined',f+'.c','/tmp/w/new/tests/p2507/trace.c','-Wl,--wrap=malloc,--wrap=calloc,--wrap=free','-o',f+'.x'],capture_output=True).returncode: return 'CC',f
        for k in '0123':
            r=subprocess.run([f+'.x'],capture_output=True,text=True,env=dict(os.environ,P2507_FAIL=k),timeout=5)
            if 'Sanitizer' in r.stderr or 'runtime error' in r.stderr: return 'SAN',f
            t=r.stdout.split(); A=sum(x[0]=='A' for x in t);F=sum(x[0]=='F' for x in t)
            if r.returncode==0 and A!=F: return 'LEAK',f
        os.remove(f+'.x'); return 'accepted ok',f
    if p.returncode!=3: return f'rc{p.returncode}',f
    return ('INTERNAL' if 'INTERNAL' in p.stderr else 'refused'),f
os.makedirs('/tmp/w/fz',exist_ok=True)
J=[(i,mut(random.choice(S))) for i in range(N)]
with ThreadPoolExecutor(2) as ex: O=list(ex.map(one,J))
print(collections.Counter(o[0] for o in O)); print([o for o in O if o[0] not in('accepted ok','refused')][:8])
