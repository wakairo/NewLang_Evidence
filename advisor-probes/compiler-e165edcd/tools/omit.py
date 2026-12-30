import subprocess,re,glob,random,collections,sys
from concurrent.futures import ThreadPoolExecutor as T
V=['be165edcd','b_norec','b_noarm','b_noreplay','b_noframe']
base=glob.glob('/tmp/w/f2270/**/*.nl',recursive=True)
def r(b,f):
    try:p=subprocess.run([f'/tmp/w/{b}/newlangc','--check',f],capture_output=True,text=True,errors='replace',timeout=6)
    except subprocess.TimeoutExpired:return 'TO',''
    m=re.findall(r'\[([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+)\]',p.stderr);return p.returncode,m[0] if m else ''
def all_(f): return f,[r(b,f) for b in V]
def rep(name,F):
    R=list(T(4).map(all_,F));print(name,len(F),'accepted by real',sum(x[1][0][0]==0 for x in R))
    for i,b in enumerate(V[1:],1):
        d=[(f,x[0],x[i]) for f,x in R if x[0]!=x[i]];print('  ',b,'changed',len(d),'newly accepted',sum(y[0]==0!=x[0] for _,x,y in d));
        for q in d[:4]:print('      ',q[0][-60:],q[1],q[2])
    return R
F=[f for f in glob.glob('/tmp/w/4b8cfdd8/tests/**/*.nl',recursive=True) if re.search('OneBacking|try_allocate_one',open(f,errors='replace').read())]
rep('F2270 inputs',base);rep('compiler tests with one-allocation',F)
random.seed(7);S=[(f,open(f).read()) for f in base if r('b_norec',f)[0]==0];import os;os.makedirs('/tmp/w/om',exist_ok=True);G=[]
for i in range(1500):
    f,s=random.choice(S);L=s.split('\n');k=random.random();a=random.randrange(len(L))
    if k<.25:del L[a];s='\n'.join(L)
    elif k<.35:L.insert(random.randrange(len(L)),L[a]);s='\n'.join(L)
    else:
        ids=list(re.finditer(r'\b[a-z_]\w*\b',s));x,y=random.choice(ids),random.choice(ids);s=s[:x.start()]+y[0]+s[x.end():]
    p=f'/tmp/w/om/{i}.nl';open(p,'w').write(s);G.append(p)
rep('random changes',G)
