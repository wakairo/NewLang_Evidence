"""nearlimit.py: functions whose check comes near the limit of work (#2596, cycle 21). A candidate that spends work on questions for its summary
loses such a function, although main accepts it; the first one, 9 lines, was found by chance (results/aa36b054/lost-h2.nl).
  nearlimit.py OLD NEW SEED LADDERS [OUTDIR]
A ladder is one function that grows by one step at a time, 0 to 9 steps: a guard, an early return, a counted loop, a product or a division that
needs a proof. At the start stands the shape of lost-h2, or (4 of 10) only a counted loop. Some steps lack their guard (bad: wrong in most places, but not decided here).
Shown: verdicts that differ, and how many programs are near the limit: OLD takes them, and they need NEAR seconds or more, or the next step of the ladder
is refused. A verdict that NEW alone gives is written to OUTDIR and has to be read by a person."""
import sys,random,subprocess,os,re,time,collections,pathlib,tempfile
from concurrent.futures import ThreadPoolExecutor
NEAR=.2
def count(k,v): return f'    let c{k} = loop (j = usize(0), n = usize(0)) {{ if (j >= len(s)) {{ break n; }} else {{ unit }}; let m = if (read(element(s, j)) == u8({v})) {{ n + usize(1) }} else {{ n }}; continue(j + usize(1), m); }};\n'
def core(r,k,bad=''):
    # c counts, w is c, and a < w and c < len / w give c * w + a < len
    g={'':f'a >= w{k} || c{k} >= h{k}','a':f'c{k} >= h{k}','c':f'a >= w{k}','eq':f'a > w{k} || c{k} >= h{k}'}[bad]
    if not bad and r.random()<.3: g=f'c{k} >= h{k} || a >= w{k}'
    x=r.choice([f'c{k} * w{k} + a',f'a + c{k} * w{k}',f'w{k} * c{k} + a'])
    use=r.choice([f'store(element(s, x{k}), u8({r.randrange(9)}));',f'if (read(element(s, x{k})) == u8({r.randrange(9)})) {{ return x{k}; }} else {{ unit }};'])
    return count(k,r.randrange(9))+f'    let w{k} = c{k};\n    if (w{k} == usize(0)) {{ return usize({r.randrange(9)}); }} else {{ unit }};\n    let h{k} = len(s) / w{k};\n    if ({g}) {{ return usize({r.randrange(9)}); }} else {{ unit }};\n    let x{k} = {x};\n    {use}\n'
def step(r,k,bad):
    t=r.randrange(7); q=r.randrange(1,9)
    if t==0: return core(r,k,r.choice(['a','c','eq']) if bad else '')
    if t==1: return f'    if (b == usize({q})) {{ return {r.choice(["a","b","len(s)","usize(7)"])}; }} else {{ unit }};\n'
    if t==2: return f'    if (a {"<=" if bad else "<"} len(s)) {{ store(element(s, a), u8({q})); }} else {{ unit }};\n'
    if t==3: return count(k,q)+f'    if (c{k} {">=" if bad else ">"} usize(0)) {{ store(element(s, c{k} - usize(1)), u8({q})); }} else {{ unit }};\n'
    if t==4: return f'    let d{k} = {"b" if bad else f"if (b == usize(0)) {{ usize({q}) }} else {{ b }}"};\n    let e{k} = len(s) / d{k};\n    if (e{k} == usize({q})) {{ return e{k}; }} else {{ unit }};\n'
    if t==5: return f'    if (b > usize(0) && a {"<=" if bad else "<"} b && b <= len(s)) {{ if (read(element(s, a)) == u8({q})) {{ return a; }} else {{ unit }}; }} else {{ unit }};\n'
    return f'    let y{k} = if (a < b) {{ {"a - b" if bad else "b - a"} }} else {{ a - b }};\n    if (y{k} < len(s)) {{ store(element(s, y{k}), u8({q})); }} else {{ unit }};\n'
def ladder(seed):
    r=random.Random(seed); wrong=r.randrange(1,10) if r.random()<.3 else -1; heavy=r.random()<.6; base=core(r,0) if heavy else count(0,r.randrange(9))+'    let x0 = c0;\n'; S=[step(r,k,k==wrong) for k in range(1,10)]; before=r.random()<.5; O=[]
    for n in range(10):
        b=''.join(S[:n]); body=(b+base if before else base+b)
        O.append((f'{seed}-{n}{"b" if 0<wrong<=n else ""}','fn f(s: span<write,u8>, a: usize, b: usize) -> usize {\n'+body+'    x0\n}\nfn main() -> unit { unit }\n'))
    return O
def ck(c,p):
    q=subprocess.Popen([c,'--check',p],stdout=-3,stderr=subprocess.PIPE); e=q.stderr.read().decode(errors='replace'); _,s,u=os.wait4(q.pid,0); q.returncode=0; x=os.waitstatus_to_exitcode(s)
    m=re.search(r'\[([A-Z0-9-]+)\]',e); return ('ok' if x==0 else m[1] if x==3 and m else f'EXIT{x}'),u.ru_utime+u.ru_stime
def main():
    old,new,seed,n=sys.argv[1:5]; out=pathlib.Path(sys.argv[5]) if len(sys.argv)>5 else None; r=random.Random(int(seed)); L=[ladder(r.randrange(10**9)) for _ in range(int(n))]
    with tempfile.TemporaryDirectory() as d:
        def one(x):
            p=f'{d}/{x[0]}.nl'; open(p,'w').write(x[1]); return ck(old,p),ck(new,p)
        P=[x for l in L for x in l]
        with ThreadPoolExecutor(4) as e: R=dict(zip((x[0] for x in P),e.map(one,P)))
    near=0; lost=[]; more=[]
    for l in L:
        for i,(k,t) in enumerate(l):
            a,b=R[k]; near+=a[0]=='ok' and (a[1]>=NEAR or (i<9 and R[l[i+1][0]][0][0]!='ok' and not l[i+1][0].endswith('b')))
            if (a[0]=='ok')!=(b[0]=='ok'): (lost if a[0]=='ok' else more).append((k,a,b)); out and (out.mkdir(parents=True,exist_ok=True),(out/(k+'.nl')).write_text(t))
    print(f'{len(P)} programs, OLD accepts {sum(a[0]=="ok" for a,_ in R.values())}, near the limit {near}, LOST {len(lost)}, only NEW {len(more)}, seconds {sum(a[1] for a,_ in R.values()):.0f} -> {sum(b[1] for _,b in R.values()):.0f}')
    print('OLD on bad ones:',collections.Counter(R[k][0][0]=='ok' for k in R if k.endswith('b')),' refusals of the others:',dict(collections.Counter(R[k][0][0] for k in R if not k.endswith('b') and R[k][0][0]!='ok')))
    for n,x in('LOST',lost),('ONLY NEW',more):
        for k,a,b in x[:15]: print(n,k,a,b)
if __name__=='__main__': main()
