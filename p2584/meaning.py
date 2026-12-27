# random C expressions; repair until accepted; the braces must group as C does
import random,more,subprocess,sys,re
from multiprocessing import Pool
def ask(b,a,z,code):
    p=subprocess.run([more.PR,str(a),str(z),code,'0'],input=b,capture_output=True)
    if p.returncode: raise SystemExit(p.stderr.decode()[:2000])
    if p.stdout.startswith(b'none'): return None
    h,o=p.stdout.split(b'\n',1); E=[]
    for _ in range(int(h.split()[5])):
        l,o=o.split(b'\n',1); x,y,k=map(int,l.split()); E.append((x,y,o[:k])); o=o[k+1:]
    return E
P={'||':1,'&&':2,'==':3,'!=':3,'<':4,'>':4,'<=':4,'>=':4,'+':6,'-':6,'*':7,'/':7,'%':7}
def num(r,d):
    if d==0 or r.random()<.3: return ('v',r.choice('abc')) if r.random()<.7 else ('n',r.randint(1,9))
    return (r.choice('+-*/%'),num(r,d-1),num(r,d-1))
def boo(r,d):
    if d==0 or r.random()<.35: return (r.choice(['==','!=','<','>','<=','>=']),num(r,1),num(r,1)) if r.random()<.7 else ('v',r.choice('pq'))
    k=r.random()
    if k<.25: return ('!',boo(r,d-1))
    if k<.35: return (r.choice(['==','!=']),boo(r,d-1),('t',r.choice(['true','false'])))
    return (r.choice(['&&','||']),boo(r,d-1),boo(r,d-1))
def c(e,rnd):
    if e[0] in 'vt': return e[1]
    if e[0]=='n': return f'usize({e[1]})'
    if e[0]=='!':
        s=c(e[1],rnd); return '!'+(s if e[1][0] in 'v!t' else f'({s})')
    p=P[e[0]]; o=[]
    for i,x in enumerate(e[1:]):
        s=c(x,rnd)
        if x[0] in P and (P[x[0]]<p or (P[x[0]]==p and i) or rnd.random()<.15): s=f'({s})'
        o.append(s)
    return f'{o[0]} {e[0]} {o[1]}'
def py(e):
    if e[0] in 'v': return e[1]
    if e[0]=='t': return e[1].title()
    if e[0]=='n': return str(e[1])
    if e[0]=='!': return f'(not {py(e[1])})'
    o={'&&':'and','||':'or','/':'//'}.get(e[0],e[0]); return f'({py(e[1])} {o} {py(e[2])})'
def back(s):
    s=s.replace('{ false } else { true }','§').replace('usize','')
    while '§' in s:
        i=s.index('§'); j=s.rindex(')',0,i); d=0
        k=j
        while True:
            d+={')':1,'(':-1}.get(s[k],0)
            if d==0: break
            k-=1
        a=s.rindex('if',0,k+1); s=s[:a]+'(not '+s[k:j+1]+')'+s[i+1:]
    s=re.sub(r'!(?!=)',' not ',s); return s.replace('{','(').replace('}',')').replace('&&',' and ').replace('||',' or ').replace('/','//').replace('true','True').replace('false','False')
def go(seed):
    r=random.Random(seed); e=boo(r,3); t=c(e,r); pre=b'fn f(a: usize, b: usize, c: usize, p: bool, q: bool) -> bool { let r = '; b=pre+t.encode()+b'; r }\n'
    for i in range(30):
        d=more.check(b)
        if not d or d[1] in('precision',): break
        E=ask(b,d[2],d[3],d[0])
        if not E and d[0].endswith('UNDERFLOW'): break
        if not E: return ('stuck',d[0],t,b.decode())
        for x,y,u in reversed(E): b=b[:x]+u+b[y:]
    else: return ('loop',t,b.decode())
    out=b[len(pre):b.rindex(b'; r }')].decode()
    for _ in range(12):
        v=dict(a=r.randint(0,12),b=r.randint(0,12),c=r.randint(0,12),p=r.random()<.5,q=r.random()<.5)
        def ev(x):
            try: return bool(eval(x,{},v))
            except ZeroDivisionError: return 'z'
        if ev(py(e))!=ev(back(out)): return ('WRONG',t,out,v)
    return ('ok',i)
if __name__=='__main__':
    import collections
    with Pool(4) as Q: R=Q.map(go,range(int(sys.argv[1])),20)
    print(collections.Counter(x[0] for x in R)); print(collections.Counter(x[1] for x in R if x[0]=='ok'))
    for x in [x for x in R if x[0]!='ok'][:8]: print(x)
