"""Loops, borrowed sums, struct members and specialised calls. The oracle runs f for all x (0..255) and k (0..3)."""
import random,subprocess,sys,os,collections
from concurrent.futures import ThreadPoolExecutor
class Bad(Exception): pass
def ck(v):
    if not 0<=v<=255: raise Bad()
    return v
def dv(a,b):
    if b==0: raise Bad()
    return a//b
class G:
    def __init__(s,seed):
        s.r=random.Random(seed); s.n=0; s.v=['x']; s.m=[]; s.pk=[]; s.py=[]; s.d=1
        s.o('let a = u8(%d);'%s.K(),'a = %s'%s.last); s.v.append('a'); s.m.append('a')
        k1,k2=s.K(),s.K(); s.o(f'let p = P {{ a: u8({k1}), b: u8({k2}) }};',f'p = [{k1},{k2}]')
        k1=s.K(); c=s.c(); t=s.r.choice([f'S::B(u8({k1}))',f'if ({c[0]}) {{ S::B(u8({k1})) }} else {{ S::A }}']); s.o(f'let q = {t};',f'q = {k1} if {"True" if t[0]=="S" else c[1]} else None')
        for _ in range(s.r.randrange(1,4)): s.st()
        e=s.ar(); s.o(f'let z = {e[0]};',f'z = {e[1]}'); s.o('z','return z')
    def o(s,k,p): s.pk.append('  '*s.d+k); s.py.append('  '*s.d+p)
    def K(s): s.last=s.r.choice([0,1,1,2,3,3,4,5,9,20,200,254,255]); return s.last
    def f(s,p): s.n+=1; return p+str(s.n)
    def a(s):
        if s.r.random()<.4: k=s.K(); return f'u8({k})',str(k)
        q=s.r.random()
        v=s.r.choice(s.v[-4:]+['a','x']); return v,v
    def c(s): k=s.K(); v=s.r.choice(s.v[-4:]+['x']); op=s.r.choice(['<','<','>','==','<=']); return f'{v} {op} u8({k})',f'{v} {op} {k}'
    def ar(s):
        v=s.r.choice(s.v[-4:]+['a','x']); q=s.r.random()
        if q<.5: k=s.r.choice([1,1,2,3]); return f'{v} + u8({k})',f'ck({v}+{k})'
        if q<.7: return f'{v} - u8(1)',f'ck({v}-1)'
        return f'u8(100) / {v}',f'dv(100,{v})'
    def wr(s):
        e=s.a(); q=s.r.random(); e=('u8(7)','7') if e[0]=='a' else e
        if q<.5 : return f'loan_write(a) {{ |r| store(r, {e[0]}) }}',f'a = {e[1]}'
        if q<.8: f=s.r.choice('ab'); return f'loan_write(p@{f}) {{ |r| store(r, {e[0]}) }}',f'p["ab".index("{f}")] = {e[1]}'
        return f'loan_write(a) {{ |r| put(r, {e[0]}) }}',f'a = {e[1]}'
    def rd(s):
        q=s.r.random(); v=s.f('v'); s.d+=0
        if q<.35: f=s.r.choice('ab'); s.o(f'let {v} = p@{f};',f'{v} = p["ab".index("{f}")]')
        elif q<.6: w=s.f('w'); k=s.K(); s.o(f'let {v} = match q {{ A => {{ u8({k}) }}, B({w}) => {{ {w} }}, }};',f'{v} = {k} if q is None else q')
        elif q<.8: h=s.r.choice(['cl','cz']); e=s.a(); s.o(f'let {v} = {h}({e[0]});',f'{v} = {h}({e[1]})')
        else:
            c=s.c(); l=s.ar(); r=s.a(); s.o(f'let {v} = if ({c[0]}) {{ {l[0]} }} else {{ {r[0]} }};',f'{v} = {l[1]} if {c[1]} else {r[1]}')
        s.v.append(v)
    def st(s):
        q=s.r.random()
        if q<.3: s.rd()
        elif q<.45: w=s.wr(); s.o(w[0]+';',w[1])
        elif q<.55:
            c=s.c(); w=s.wr(); s.o(f'if ({c[0]}) {{ {w[0]} }} else {{ unit }};',f'if {c[1]}: {w[1]}')
        elif s.d==1: s.loop()
        else: s.rd()
    def loop(s):
        i=s.f('i'); m=s.r.randrange(3); w=s.f('w'); g=s.f('g'); sv=s.v[:]; e0=s.a(); brk=s.r.random()<.5; val=s.r.random()<.6
        out=s.f('o')
        s.o((f'let {out} = ' if val else '')+f'loop ({i} = usize(0), {w} = {e0[0]}) {{',f'{i} = 0; {w} = {e0[1]}')
        s.py.append('  '*s.d+'while True:'); s.d+=1; s.v+= [w]
        s.o(f'if ({i} < k) {{',f'if {i} < k:'); s.d+=1
        for _ in range(s.r.randrange(1,4)):
            s.st()
        if brk:
            c=s.c(); b=s.a(); s.o(f'if ({c[0]}) {{ break {b[0] if val else "unit"}; }} else {{ unit }};',f'if {c[1]}:\n'+'  '*(s.d+1)+f'{out} = {b[1]}; break')
        e=s.ar() if s.r.random()<.4 else s.a(); s.o(f'continue({i} + usize(1), {e[0]});',f'{w} = {e[1]}; {i} += 1; continue')
        s.d-=1; s.v=sv+[w]; b=s.a(); s.o(f'}} else {{ break {b[0] if val else "unit"}; }}','else:'); s.py.append('  '*(s.d+1)+f'{out} = {b[1]}; break')
        s.d-=1; s.o('};','pass'); s.v=sv+([out] if val else [])
def prog(g,want):
    H="struct P { a: u8, b: u8 }\nsum S { A, B(u8) }\nfn cl(v: u8) -> u8 { if (v < u8(9)) { v } else { u8(9) } }\nfn cz(v: u8) -> u8 { if (v == u8(0)) { u8(1) } else { v } }\nfn put(r: ref<write,u8>, v: u8) -> unit { store(r, v) }\n"
    ns=dict(ck=ck,dv=dv,cl=lambda v:min(v,9),cz=lambda v:v or 1)
    try: exec("def f(x,k):\n"+'\n'.join(g.py),ns)
    except SyntaxError: print('\n'.join(g.py)); raise
    F=ns['f']; bad=0
    if not any('loop' in l for l in g.pk): return None
    for x in range(256):
        for k in range(4):
            try: F(x,k)
            except Bad: bad+=1
    if want=='legal' and bad or want=='rare' and not 0<bad<=60: return None
    m=''
    if not bad:
        for j in range(8):
            x=g.r.choice([0,1,9,255,g.r.randrange(256)]); k=j%4; m+=f"let r{j} = f(u8({x}), usize({k})); assert(r{j} == u8({F(x,k)})); "
    elif g.r.random()<.5: # a caller that never triggers the failure must not hide it
        for x in range(256):
            try: F(x,1)
            except Bad: continue
            m=f"let r = f(u8({x}), usize(1)); "; break
    return H+"fn f(x: u8, k: usize) -> u8 {\n"+'\n'.join(g.pk)+"\n}\nfn main() -> unit { "+m+"unit }\n",bad
def one(a):
    seed,N,tag=a; z=None
    for i in range(4000):
        z=prog(G(seed*10000+i),'rare' if seed%2 else 'legal')
        if z: break
    if not z: return seed,'nogen',0,''
    t,bad=z; p=f"/tmp/ev/v/{tag}{seed}"; open(p+'.nl','w').write(t)
    q=subprocess.run([N,'--check',p+'.nl'],capture_output=True,text=True); d=q.stderr+q.stdout
    if q.returncode:
        code=(d.split('error(')[1].split(')')[0] if 'error(' in d else 'CRASH%d'%q.returncode)+d[d.find('['):d.find(']')+1]; os.remove(p+'.nl'); return seed,'reject',bool(bad),code
    if bad: return seed,'UNSOUND',True,str(bad)
    q=subprocess.run([N,p+'.nl'],capture_output=True,text=True)
    if q.returncode: return seed,'c17stop',False,q.stderr.split('[')[-1][:60]
    open(p+'.c','w').write(q.stdout)
    q=subprocess.run(['gcc','-std=c17','-Wall','-Wextra','-Werror','-pedantic','-O1','-fsanitize=undefined','-fno-sanitize-recover=all',p+'.c','-o',p],capture_output=True,text=True)
    if q.returncode: return seed,'CCFAIL',False,q.stderr[:200]
    q=subprocess.run([p],capture_output=True,text=True)
    if q.returncode: return seed,'WRONG',False,q.stderr[:200]
    for e in('.nl','.c',''): os.remove(p+e)
    return seed,'native',False,''
if __name__=='__main__':
    N,tag,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,[(s,N,tag) for s in range(a,b)]))
    print(tag,collections.Counter((r[1],'illegal' if r[2] else 'legal') for r in R))
    for l in(0,1): print(['legal','illegal'][l],collections.Counter(r[3] for r in R if r[1]=='reject' and r[2]==bool(l)).most_common(9))
    for r in [r for r in R if r[1] in('UNSOUND','CCFAIL','WRONG','c17stop')][:12]: print(r)
