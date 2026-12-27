import random,subprocess,sys,os,concurrent.futures as cf,tempfile
F=sys.argv[1]; N0=int(sys.argv[2]); N1=int(sys.argv[3])
D=sys.argv[4]; os.makedirs(D,exist_ok=True)
KINDS=['jw','jr','sw','sr','rw','tw','tr','xw','xr','xw']
TY={'jw':'ref<write,usize>','jr':'ref<read,usize>','sw':'ref<write,S>','sr':'ref<read,S>','rw':'ref<write,Array<usize,2>>','rr':'ref<read,Array<usize,2>>','xw':'span<write,S>','xr':'span<read,S>','tw':'span<write,usize>','tr':'span<read,usize>'}
def gen(seed):
    R=random.Random(seed)
    nf=R.choice([1,1,2,2,3])
    sigs=[[R.choice(KINDS) for _ in range(R.choice([1,2,2,3,3]))] for _ in range(nf)]
    acc=[0]
    def cells(ps,write=False):
        out=[]
        for i,k in enumerate(ps):
            if write and k[1]!='w': continue
            p=f'p{i}'
            if k[0]=='j': out.append(p)
            if k[0]=='s': out+= [p+'@x',p+'@y']
            if k[0]=='r': out+= [f'element(array_span({p}), usize({c}))' for c in(0,1)]
            if k[0]=='x': out+= [f'element({p}, usize({c}))@{g}' for c in(0,1) for g in 'xy'] if 0 else [f'e{i}{c}@{g}' for c in(0,1) for g in 'xy']
            if k[0]=='t': out+= [f'element({p}, usize({c}))' for c in(0,1)]
        return out
    def val(ps):
        c=cells(ps)
        r=R.random()
        if r<.35: return 'usize(0)'
        if r<.6: return 'usize(99)'
        if r<.7: return 'v'
        return f'read({R.choice(c)})'
    def args(ps,target):
        # all from own params by derivation
        out=[]
        for k in target:
            o=[]
            for i,q in enumerate(ps):
                p=f'p{i}'
                if k[1]=='w' and q[1]!='w': continue
                if k[0]==q[0]: o+= [p,p]
                if k[0]=='j' and q[0]=='s': o+=[p+'@x',p+'@y']
                if k[0]=='j' and q[0]=='t': o+=[f'element({p}, usize({c}))' for c in(0,1)]
                if k[0]=='j' and q[0]=='r': o+=[f'element(array_span({p}), usize({c}))' for c in(0,1)]
                if k[0]=='j' and q[0]=='x': o+=[f'e{i}{c}@{g}' for c in(0,1) for g in 'xy']
                if k[0]=='s' and q[0]=='x': o+=[f'e{i}{c}' for c in(0,1)]
                if k[0]=='t' and q[0]=='r': o+=[f'array_span({p})',f'array_span({p})']
            if not o: return None
            out.append(R.choice(o))
        return out
    def call(ps):
        k=R.randrange(nf); a=args(ps,sigs[k])
        if a is None: return None
        return f'f{k}('+', '.join(['a']+a+[R.choice(['v','usize(0)','usize(99)']),'m'])+')'
    def access(e):
        acc[0]+=1
        return f'/*A{acc[0]}:{e}*/ let z{acc[0]} = read(element(a, {e}));'
    def stmts(ps,depth,rec=True):
        s=[]
        for _ in range(R.choice([1,2,2,3])):
            r=R.random(); w=cells(ps,True)
            if r<.4 and w: s.append(f'store({R.choice(w)}, {val(ps)});')
            elif r<.46 and [i for i,k in enumerate(ps) if k[0] in 'sx' and k[1]=='w']:
                i=R.choice([i for i,k in enumerate(ps) if k[0] in 'sx' and k[1]=='w']); d=f'p{i}' if ps[i][0]=='s' else f'e{i}{R.choice([0,1])}'
                s.append(f'store({d}, S{{x: {val(ps)}, y: {val(ps)}}});')
            elif r<.52 and depth<1 and rec:
                acc[0]+=1; s.append(f'let l{acc[0]} = loop (i{acc[0]} = usize(0)) {{ if (i{acc[0]} < usize(2)) {{ {stmts(ps,depth+1,rec)} continue(i{acc[0]} + usize(1)); }} else {{ break(i{acc[0]}); }} }};' if 0 else (lambda q: f'let l{q} = loop (i{q} = usize(0)) {{ if (i{q} < usize(2)) {{ {stmts(ps,depth+1,rec)} continue(i{q} + usize(1)); }} else {{ break i{q}; }} }};')(acc[0]))
            elif r<.7:
                c=call(ps) if rec else None
                if c:
                    if R.random()<.5: s.append(f'{c};')
                    else:
                        acc[0]+=1; x=f'c{acc[0]}'; s.append(f'let {x} = {c}; if ({x} < len(a)) {{ {access(x)} unit }} else {{ unit }};')
            elif depth<2:
                e=R.choice(['v',f'read({R.choice(cells(ps))})',f'read({R.choice(cells(ps))})'])
                inner=stmts(ps,depth+1,rec)
                tail=access(e if R.random()<.8 else R.choice(['v',f'read({R.choice(cells(ps))})']))
                s.append(f'if ({e} < len(a)) {{ {inner} {tail} unit }} else {{ {stmts(ps,depth+1,rec) if R.random()<.3 else ""} unit }};')
        return ' '.join(s)
    t='struct S { x: usize, y: usize }\n'
    for k,ps in enumerate(sigs):
        body=stmts(ps,0)
        if 'f' not in body: pass
        guard=''.join(f'if (len(p{i}) < usize(2)) {{ return usize(0); }} else {{ unit }}; ' for i,q in enumerate(ps) if q[0] in 'tx')+''.join(f'let e{i}0 = element(p{i}, usize(0)); let e{i}1 = element(p{i}, usize(1)); ' for i,q in enumerate(ps) if q[0]=='x')
        rc=call(ps) or 'usize(0)'
        t+=f'fn f{k}(a: span<read,u8>, '+', '.join(f'p{i}: {TY[q]}' for i,q in enumerate(ps))+f', v: usize, n: usize) -> usize {{ {guard}if (n == usize(0)) {{ {stmts(ps,1,False)} return {val(ps)}; }} else {{ unit }}; let m = n - usize(1); {body} {R.choice([val(ps),rc])} }}\n'
    # main
    m=''
    for c in range(3):
        k=R.randrange(nf); ps=sigs[k]
        base=['sw','rw','jw']
        locs='let s = S{x:usize(0),y:usize(1)}; let r = Array<usize,2>{usize(0),usize(1)}; let j = usize(0); let x = Array<S,2>{S{x:usize(0),y:usize(0)},S{x:usize(0),y:usize(1)}};'
        names=['p0','p1','p2']
        src=['sw','rw','jw','xw']
        if R.random()<.7: 
            z=R.choice([0,1]); 
        a=args(src,ps)
        if a is None: a=['p0']*len(ps)
        # concentrate overlap
        if R.random()<.6:
            for _ in range(8):
                b=args(src,ps)
                if b and len({x[:2] if x[0]=='p' else x[-20:] for x in b})<len(b): a=b;break
        v=R.choice(['usize(0)','usize(99)']); n=R.choice([1,2,3])
        m+=f'fn t{c}() -> unit {{ let d = Array<u8,1>{{u8(1)}}; {locs} let q = loan_read(d) {{ |a0| loan_write(s) {{ |p0| loan_write(r) {{ |p1| loan_write(j) {{ |p2| loan_write(x) {{ |p9| let p3 = array_span(p9); let e30 = element(p3, usize(0)); let e31 = element(p3, usize(1)); f{k}('+', '.join(['array_span(a0)']+a+[v,f'usize({n})'])+') } } } } }; unit }\n'
    t+=m+'fn main() -> unit { t0(); t1(); t2(); unit }\n'
    return t
import re
def one(seed):
    t=gen(seed)
    if not re.search(r'\bf\d\(a,',t): return seed,'norec',''
    p=f'{D}/{seed}.nl'; plain=re.sub(r'/\*A\d+:(.*?)\*/ ','',t); open(p,'w').write(plain)
    try: r=subprocess.run([F,'--check',p],capture_output=True,text=True,timeout=60)
    except subprocess.TimeoutExpired: return seed,'timeout',''
    code=re.search(r'\[([A-Z0-9-]+)\]',r.stderr); code=code.group(1) if code else ''
    q=f'{D}/{seed}a.nl'; open(q,'w').write(re.sub(r'/\*A\d+:(.*?)\*/ (let z\d+ = .*?;)',lambda m:f'if ({m.group(1)} < len(a)) {{ {m.group(2)} unit }} else {{ assert(false); unit }};',t))
    c=f'{D}/{seed}.c'; e=f'{D}/{seed}.x'
    g=subprocess.run([F,q],capture_output=True,text=True)
    run='nocompile:'+(re.search(r'\[([A-Z0-9-]+)\]',g.stderr) or [0,'?'])[1] if g.returncode else ''
    if not g.returncode:
        open(c,'w').write(g.stdout)
        b=subprocess.run(['gcc-14','-w','-O0',c,'-o',e],capture_output=True,text=True)
        if b.returncode: run='GCC'
        else:
            try:
                x=subprocess.run([e],capture_output=True,text=True,timeout=10); run='ok' if x.returncode==0 else 'limit' if 'recursion' in x.stderr else 'bad' if 'assertion' in x.stderr else f'crash{x.returncode}'
            except subprocess.TimeoutExpired: run='slow'
    chk='accept' if r.returncode==0 else 'crash' if r.returncode not in(3,) else 'refuse:'+code
    emit=''
    if r.returncode==0:
        g=subprocess.run([F,p],capture_output=True,text=True)
        if g.returncode: emit=' NOEMIT:'+g.stderr[:90]
    for z in (c,e,q):
        if os.path.exists(z) : os.remove(z)
    if chk!='accept' and chk!='crash': os.remove(p)
    return seed,chk+emit,run
if __name__=='__main__':
    from collections import Counter
    C=Counter()
    with cf.ThreadPoolExecutor(4) as ex:
        for s,a,b in ex.map(one,range(N0,N1)):
            C[a,b]+=1
            if a.startswith('accept') and (b!='ok' or 'NOEMIT' in a) or a.startswith('crash') or b.startswith('GCC') or b.startswith('crash'): print(s,a,b)
    for k,v in C.most_common(40): print(v,k)
