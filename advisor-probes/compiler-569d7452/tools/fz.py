import random,subprocess,re,os,glob,collections,sys
from concurrent.futures import ThreadPoolExecutor
random.seed(int(sys.argv[1])); N=int(sys.argv[2])
S=[open(f).read() for f in ['/tmp/p/six/00_base.nl','/tmp/p/six/02_copy_field_in_owner.nl','/tmp/p/six/16_if_select.nl','/tmp/p/loop/a_three_owners.nl','/tmp/p/loop/b_three_slots.nl']+glob.glob('/tmp/new/tests/p2557/holding/*')+glob.glob('/tmp/new/tests/p2557/owner-continue/owner-*.nl')]
def mut(s):
    for _ in range(random.choice([1,1,2])):
        L=s.split('\n'); k=random.random(); i=random.randrange(len(L))
        if k<.3: del L[i]
        elif k<.45: L.insert(random.randrange(len(L)),L[i])
        elif k<.6:
            j=random.randrange(len(L)); L[i],L[j]=L[j],L[i]
        else:
            ids=[m for m in re.finditer(r'\b[a-z_]\w*\b',s)]; a,b=random.choice(ids),random.choice(ids)
            s=s[:a.start()]+b[0]+s[a.end():]; continue
        s='\n'.join(L)
    return s
def one(a):
    try: return one_(a)
    except subprocess.TimeoutExpired: return 'TIMEOUT',str(a[0])
def one_(a):
    n,s=a; f=f'/tmp/p/fz/{sys.argv[1]}_{n}'; open(f+'.nl','w').write(s)
    p=subprocess.run(['/tmp/b-new/newlangc','--check',f+'.nl'],capture_output=True,text=True,timeout=60)
    if p.returncode==0:
        q=subprocess.run(['/tmp/b-new/newlangc','--emit-c17-to',f+'.c',f+'.nl'],capture_output=True,text=True)
        if q.returncode: return 'C17 refused '+re.findall(r'\[([A-Z0-9-]+)\]',q.stderr)[0],f
        if subprocess.run(['gcc-14','-std=c17','-O1','-fsanitize=address,undefined',f+'.c','/tmp/new/tests/p2507/trace.c','-Wl,--wrap=malloc,--wrap=calloc,--wrap=free','-o',f+'.x'],capture_output=True).returncode: return 'CC',f
        for k in '012':
            r=subprocess.run([f+'.x'],capture_output=True,text=True,env=dict(os.environ,P2507_FAIL=k),timeout=5)
            if 'Sanitizer' in r.stderr or 'runtime error' in r.stderr: return 'SAN',f
            t=r.stdout.split(); A=sum(x[0]=='A' for x in t);F=sum(x[0]=='F' for x in t)
            if r.returncode==0 and A!=F: return 'LEAK',f
        os.remove(f+'.x'); return 'accepted ok',f
    if p.returncode!=3: return f'rc{p.returncode}',f
    return ('INTERNAL' if 'INTERNAL' in p.stderr else 'refused'),f
os.makedirs('/tmp/p/fz',exist_ok=True)
J=[(i,mut(random.choice(S))) for i in range(N)]
with ThreadPoolExecutor(4) as ex: O=list(ex.map(one,J))
print(collections.Counter(o[0] for o in O)); print([o for o in O if o[0] not in('accepted ok','refused')][:8])
