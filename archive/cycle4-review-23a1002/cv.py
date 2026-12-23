"""usize<->u8 conversions, usize arithmetic and comparisons with 0, with a struct in the module. f runs for n 0..600, x 0..255 samples."""
import random,subprocess,collections,os,sys
from concurrent.futures import ThreadPoolExecutor
class Bad(Exception): pass
M=2**64
def cv(v):
    if not 0<=v<256: raise Bad()
    return v
def us(v):
    if not 0<=v<M: raise Bad()
    return v
def dv(a,b):
    if b==0: raise Bad()
    return a//b
def md(a,b):
    if b==0: raise Bad()
    return a%b
class G:
    def __init__(s,seed):
        s.r=random.Random(seed); s.q=['n']; s.b=['x']; s.k=[]; s.p=[]; s.d=1; s.n=0
        s.o('let o = P { a: x, b: u8(3) };','o=x')
        if s.r.random()<.5: s.o('let t = n;','t=n'); s.q.append('t'); s.mt=1
        else: s.mt=0
        for _ in range(s.r.randrange(3,7)): s.st()
        e=s.qe(1); s.o(f'let z = {e[0]};',f'z={e[1]}'); s.o('let w = u8(z % usize(256));','w=cv(z%256)'); s.o('w','return w')
    def o(s,k,p): s.k.append('  '*s.d+k); s.p.append('  '*s.d+p)
    def f(s,c): s.n+=1; return c+str(s.n)
    def qe(s,d=0):
        r=s.r; q=r.random(); v=r.choice(s.q[-3:]+['n'])
        if q<.3 or d>2: return v,v
        if q<.4: k=r.choice([0,1,2,255,256,300]); return f'usize({k})',str(k)
        if q<.5: b=r.choice(s.b); return f'usize({b})',b
        a,b=s.qe(d+1),s.qe(d+1); op=r.choice('+-/%'); k=r.choice([1,2,7,255,256])
        if r.random()<.6: b=(f'usize({k})',str(k))
        for_=[]
        for z in(a,b):
            if ' ' in z[0]: v=s.f('h'); s.o(f'let {v} = {z[0]};',f'{v}={z[1]}'); z=(v,v)
            for_.append(z)
        a,b=for_
        return f'{a[0]} {op} {b[0]}',{'+':f'us({a[1]}+{b[1]})','-':f'us({a[1]}-{b[1]})','/':f'dv({a[1]},{b[1]})','%':f'md({a[1]},{b[1]})'}[op]
    def c(s):
        v=s.r.choice(s.q[-3:]+['n']); k=s.r.choice([0,0,1,5,255,256,256,300]); op=s.r.choice(['<','<=','>','>=','==','!='])
        if s.r.random()<.2: return f'usize({k}) {op} {v}',f'{k}{op}{v}'
        return f'{v} {op} usize({k})',f'{v}{op}{k}'
    def cc(s):
        a=s.c()
        if s.r.random()<.3: b=s.c(); j=s.r.choice(['&&','||']); return f'{a[0]} {j} {b[0]}',f'({a[1]} {"and" if j=="&&" else "or"} {b[1]})'
        return a
    def st(s):
        q=s.r.random(); r=s.r
        if q<.3: e=s.qe(); v=s.f('q'); s.o(f'let {v} = {e[0]};',f'{v}={e[1]}'); s.q.append(v)
        elif q<.75:
            c=s.cc(); e=s.qe(1); v=s.f('b'); alt=r.choice(s.b)
            arms=(f'u8({e[0]})',f'cv({e[1]})'),(alt,alt)
            if r.random()<.4: arms=arms[::-1]
            s.o(f'let {v} = if ({c[0]}) {{ {arms[0][0]} }} else {{ {arms[1][0]} }};',f'{v}=({arms[0][1]}) if {c[1]} else ({arms[1][1]})'); s.b.append(v)
        elif q<.85 and s.mt: e=s.qe(); s.o(f'loan_write(t) {{ |r| store(r, {e[0]}) }};' if ' t' not in ' '+e[0].replace('(',' ') else 'unit;',f't={e[1]}' if ' t' not in ' '+e[0].replace('(',' ') else 'pass')
        else: v=s.f('b'); c=s.cc(); s.o(f'let {v} = if ({c[0]}) {{ u8(1) }} else {{ u8(0) }};',f'{v}=1 if {c[1]} else 0'); s.b.append(v)
def one(a):
    seed,N=a; want=seed%2
    for i in range(3000):
        g=G(seed*10000+i); ns=dict(cv=cv,us=us,dv=dv,md=md); exec('def f(n,x):\n'+'\n'.join(g.p),ns); bad=0; T=[]
        for n in list(range(0,40))+list(range(240,320))+[511,512,1000,2**32,2**40,M-300,M-256,M-1]:
            for x in(0,1,7,128,255):
                try: T.append((n,x,ns['f'](n,x)))
                except Bad: bad+=1
        if (bad==0)!=(want==0) or 'u8(' not in ''.join(g.k): continue
        if want and bad>120: continue
        break
    else: return seed,'nogen','',0
    m='' if bad else ''.join(f'let r{j} = f(usize({n}), u8({x})); assert(r{j} == u8({v})); ' for j,(n,x,v) in enumerate(g.r.sample(T,12)))
    p=f'/tmp/ev/r4/w/cv{seed}'; open(p+'.nl','w').write('struct P { a: u8, b: u8 }\nfn f(n: usize, x: u8) -> u8 {\n'+'\n'.join(g.k)+'\n}\nfn main() -> unit { '+m+'unit }\n')
    q=subprocess.run([N,p+'.nl'],capture_output=True,text=True)
    if q.returncode: return seed,'reject'+str(q.returncode),q.stderr[q.stderr.find('error'):q.stderr.find(']')+1],bad
    if bad: return seed,'UNSOUND','',bad
    open(p+'.c','w').write(q.stdout)
    for cc in(['gcc','-O1','-fsanitize=undefined'],['gcc-14','-O2']):
        q=subprocess.run(cc+['-std=c17','-Wall','-Wextra','-Werror','-pedantic',p+'.c','-o',p],capture_output=True,text=True)
        if q.returncode: return seed,'CCFAIL',q.stderr[:300],0
        if subprocess.run([p],capture_output=True).returncode: return seed,'WRONG','',0
    return seed,'native','',0
if __name__=='__main__':
    os.makedirs('/tmp/ev/r4/w',exist_ok=True)
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,[(s,sys.argv[1]) for s in range(int(sys.argv[2]),int(sys.argv[3]))]))
    print(collections.Counter((r[1],'illegal' if r[3] else 'legal') for r in R)); print(collections.Counter(r[2] for r in R if r[1].startswith('rej')).most_common(12))
    for r in [r for r in R if r[1] in('UNSOUND','CCFAIL','WRONG')][:8]: print(r)
