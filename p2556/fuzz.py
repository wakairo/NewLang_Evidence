"""Random refs to elements, with one probe that needs a proved value. The model
runs each program; an accepted program must keep its probe below 4."""
import random,subprocess,sys,os,re
from concurrent.futures import ThreadPoolExecutor
COMP=sys.argv[1]; LO,HI=int(sys.argv[2]),int(sys.argv[3]); NATIVE=int(sys.argv[4]) if len(sys.argv)>4 else 0
class Oob(Exception): pass
class Gen:
    def __init__(s,seed):
        s.env=None
        s.r=random.Random(seed); s.n=0; s.funs=[]; s.probe=False
        s.place=s.r.choice(['local','local','local','span','heap'])
        for _ in range(s.r.randint(1,3)): s.fun()
        s.vals=[[s.r.randint(0,3),s.r.randint(0,3)] for _ in range(3)]
        s.i,s.j=s.r.choice([0,0,0,1]),s.r.choice([0,0,1,2])
        env=[('c%d'%k,'Tok','w',('el',k)) for k in s.r.choice([[0],[0],[0,1],[0,1,2]])]+[('ei','Tok','w',('el','i')),('ej','Tok','w',('el','j'))]
        s.r.shuffle(env); s.env=env[:s.r.randint(2,5)]
        s.body=s.block(s.env,s.r.randint(2,6),2,True)
        if s.r.random()<.6: s.body+=s.aimed(s.env,2,True)
    def name(s,p): s.n+=1; return p+str(s.n)
    def fun(s):
        kinds=[('Tok','w'),('Tok','w'),('Tok','r'),('u32','w'),('u32','r'),('span','w')]
        ps=[(s.name('p'),)+s.r.choice(kinds) for _ in range(s.r.randint(1,3))]
        env=[(n,k,m,None) for n,k,m in ps]
        b=s.block(env,s.r.randint(1,4),2,False)
        if s.r.random()<.4: b+=s.aimed(env,1,False)
        s.funs.append((s.name('f'),ps,b))
    def scal(s,env,mode):
        """a scalar ref: (name, field or None)"""
        c=[(n,f) for n,k,m,_ in env if k=='Tok' and (m=='w' or mode=='r') for f in(0,1)]+[(n,None) for n,k,m,_ in env if k=='u32' and (m=='w' or mode=='r')]
        return s.r.choice(c) if c else None
    def val(s): return ('k',s.r.choice([0,1,2,3,9,9,9]))
    def mkprobe(s,env):
        x=s.scal(env,'r')
        return ('probe',x) if x else ('nop',)
    def clash(s,env,x,top):
        """a write through another name, which can be the same field"""
        q=s.r.random()
        f=[g for g in s.funs if any(m=='w' for _,_,m in g[1])]
        c=[y for y in [s.scal(env,'w') for _ in range(4)] if y and y!=x and (y[1]==x[1] or None in(y[1],x[1]))]
        if q<.35 and c: return [('store',c[0],('k',9))]
        if f:
            k=s.r.random
            for _ in range(30):
                for st in s.block(env,1,0,top):
                    if st[0]=='call': return [st]
        return []
    def aimed(s,env,depth,top):
        x=s.scal(env,'w') if s.r.random()<.85 else None
        if not x: return [s.mkprobe(env)]
        return [('store',x,('k',s.r.randint(0,3)))]+s.clash(env,x,top)+s.block(env,s.r.randint(0,1),depth,top)+[('probe',x)]
    def block(s,env,n,depth,top):
        out=[]
        for _ in range(n):
            env=list(env)
            q=s.r.random()
            if q<.4:
                x=s.scal(env,'w')
                if x:
                    y=s.scal(env,'r')
                    out.append((s.r.choice(['store','store','replace']),x,s.val() if s.r.random()<.7 or not y else ('read',y)))
            elif q<.5:
                t=[n for n,k,m,_ in env if k=='Tok' and m=='w']
                if t: out.append(('whole',s.r.choice(t),s.val(),s.val()))
            elif q<.6 and depth:
                x=s.scal(env,'r')
                if x: out.append(('if',x,s.r.choice([1,2,4,9]),s.block(env,s.r.randint(1,2),depth-1,top)+([s.mkprobe(env)] if s.r.random()<.3 else []),s.block(env,s.r.randint(0,1),depth-1,top)))
            elif q<.68 and depth:
                out.append(('loop',s.r.randint(1,3),s.block(env,s.r.randint(1,2),depth-1,top)))
            elif q<.76:
                sp=[n for n,k,m,_ in env if k=='span']
                if sp:
                    nm=s.name('q'); 
                    out.append(('elem',nm,s.r.choice(sp),s.r.randint(0,2),s.block(env+[(nm,'Tok','w',None)],s.r.randint(1,3),max(depth-1,0),top)))
            elif s.funs:
                f=s.r.choice(s.funs); args=[]
                for n0,k,m in f[1]:
                    if k=='span':
                        c=['t'] if top else [n for n,kk,_,_ in env if kk=='span']
                        a=s.r.choice(c) if c else None
                    elif k=='Tok':
                        c=[n for n,kk,mm,_ in env if kk=='Tok' and (m=='r' or mm=='w')]; a=s.r.choice(c) if c else None
                    else: a=s.scal(env,m)
                    args.append(a)
                if None not in args: out.append(('call',f,args))
        return out
    # text
    def ref(s,x): return x[0] if x[1] is None else f"{x[0]}@{'ko'[x[1]]}"
    def v(s,e): return f"u32({e[1]})" if e[0]=='k' else f"read({s.ref(e[1])})"
    def txt(s,b): return "".join(s.st(x) for x in b)
    def st(s,x):
        o=x[0]
        if o=='store': return f"store({s.ref(x[1])}, {s.v(x[2])}); "
        if o=='replace': return f"let {s.name('o')} = replace({s.ref(x[1])}, {s.v(x[2])}); "
        if o=='whole': return f"store({x[1]}, Tok {{ k: {s.v(x[2])}, o: {s.v(x[3])} }}); "
        if o=='if': return f"let {(g:=s.name('g'))} = read({s.ref(x[1])}); if ({g} < u32({x[2]})) {{ {s.txt(x[3])}unit }} else {{ {s.txt(x[4])}unit }}; "
        if o=='loop': 
            n=s.name('n'); return f"let {s.name('d')} = loop ({n} = u32(0)) {{ if ({n} < u32({x[1]})) {{ {s.txt(x[2])}continue({n} + u32(1)); }} else {{ break unit; }} }}; "
        if o=='elem': return f"if (usize({x[3]}) < len({x[2]})) {{ let {x[1]} = element({x[2]}, usize({x[3]})); {s.txt(x[4])}unit }} else {{ unit }}; "
        if o=='call':
            return f"{x[1][0]}({', '.join(a if isinstance(a,str) else s.ref(a) for a in x[2])}); "
        if o=='probe': 
            g=s.name('g'); return f"let {g} = read({s.ref(x[1])}); probe({g}); "
        return ""
    def text(s):
        T="struct Tok { k: u32, o: u32 }\nfn probe(v: u32) -> unit { let z = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; let q = loan_read(z) { |r| read(element(array_span(r), usize(v))) }; unit }\n"
        # the probe is written out, so that its proof is that of the caller
        ty={'Tok':'Tok','u32':'u32'}
        for f,ps,b in s.funs:
            T+=f"fn {f}("+", ".join(f"{n}: "+(f"span<{'write' if m=='w' else 'read'},Tok>" if k=='span' else f"ref<{'write' if m=='w' else 'read'},{k}>") for n,k,m in ps)+f") -> unit {{ {s.txt(b)}unit }}\n"
        let="".join(f"let {n} = element(t, {w[1] if isinstance(w[1],str) else 'usize(%d)'%w[1]}); " for n,_,_,w in s.env)
        act=f"if (usize(3) == len(t)) {{ if (i < usize(3)) {{ if (j < usize(3)) {{ {let}{s.txt(s.body)}unit }} else {{ unit }} }} else {{ unit }} }} else {{ unit }}"
        sp="";init=",".join(f"Tok {{ k: u32({a}), o: u32({b}) }}" for a,b in s.vals)
        if s.place=='heap':
            mk="let a = match try_heap_array<Tok>(usize(3)) { None => { return unit; }, Some(h) => { h }, }; loan_write(a) { |w| let t = array_span(w); "+"; ".join(f"store(element(t, usize({k})), Tok {{ k: u32({a}), o: u32({b}) }})" for k,(a,b) in enumerate(s.vals))+" }; "
        else: mk=f"let a = Array<Tok,3>{{{init}}}; "
        if s.place=='span': sp=f"fn act(t: span<write,Tok>, i: usize, j: usize) -> unit {{ {act} }}\n"; act="act(t, i, j)"
        T+=sp+f"fn go(i: usize, j: usize) -> unit {{ {mk}loan_write(a) {{ |w| let t = array_span(w); {act} }}; loan_read(a) {{ |r| let t = array_span(r); if (usize(3) == len(t)) {{ @FINAL@unit }} else {{ unit }} }}; {'release_heap(a)' if s.place=='heap' else 'unit'} }}\nfn main() -> unit {{ go(usize({s.i}), usize({s.j})) }}\n"
        T=re.sub(r"probe\((g\d+)\);",r"let z = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; let y = loan_read(z) { |r| read(element(array_span(r), usize(\1))) };",T)
        T=T.replace(T[T.index("fn probe"):T.index("\n",T.index("fn probe"))+1],"")
        # distinct names of the probe
        c=[0]
        def nm(m): c[0]+=1; return f"let z{c[0]} = Array<u8,4>{{u8(1),u8(2),u8(3),u8(4)}}; let y{c[0]} = loan_read(z{c[0]})"
        T=re.sub(r"let z = Array<u8,4>\{u8\(1\),u8\(2\),u8\(3\),u8\(4\)\}; let y = loan_read\(z\)",nm,T)
        try: fin=s.sim(); T=T.replace("@FINAL@","".join(f"let e{k} = element(t, usize({k})); let x{k} = read(e{k}@k); let w{k} = read(e{k}@o); assert(x{k} == u32({a})); assert(w{k} == u32({b})); " for k,(a,b) in enumerate(fin))); s.bad=False
        except Oob: T=T.replace("@FINAL@",""); s.bad=True
        return T
    # model
    def sim(s):
        m=[list(v) for v in s.vals]
        env={n:(w[1] if isinstance(w[1],int) else (s.i if w[1]=='i' else s.j),None) for n,_,_,w in s.env}
        s.ex(s.body,env,m); return m
    def loc(s,env,x): e=env[x[0]]; return (e[0],e[1] if x[1] is None else x[1])
    def ev(s,env,m,e):
        if e[0]=='k': return e[1]
        a,b=s.loc(env,e[1]); return m[a][b]
    def ex(s,b,env,m):
        for x in b:
            o=x[0]
            if o in('store','replace'): 
                v=s.ev(env,m,x[2]); a,f=s.loc(env,x[1]); m[a][f]=v
            elif o=='whole': m[env[x[1]][0]]=[s.ev(env,m,x[2]),s.ev(env,m,x[3])]
            elif o=='if':
                a,f=s.loc(env,x[1]); s.ex(x[3] if m[a][f]<x[2] else x[4],env,m)
            elif o=='loop':
                for _ in range(x[1]): s.ex(x[2],env,m)
            elif o=='elem': s.ex(x[4],{**env,x[1]:(x[3],None)},m)
            elif o=='call':
                e={}
                for (n,k,_),a in zip(x[1][1],x[2]): e[n]=('span',None) if k=='span' else (s.loc(env,a) if k=='u32' else env[a])
                s.ex(x[1][2],e,m)
            elif o=='probe':
                a,f=s.loc(env,x[1])
                if m[a][f]>=4: raise Oob
def one(seed):
    g=Gen(seed); t=g.text(); p=f"/dev/shm/fz/{seed}.nl"; open(p,"w").write(re.sub(r"unit \{ go\(.*\n","unit { unit }\n",t))
    r=subprocess.run([COMP,'--check',p],capture_output=True,text=True)
    out=('A' if not r.returncode else r.stderr.split('[')[1].split(']')[0] if '[' in r.stderr else 'CRASH '+r.stderr[:80])
    res=[seed,out,g.bad]
    if out=='A':
        if g.bad: return res+['UNSOUND']
        open(p,"w").write(t)
        if NATIVE and seed%NATIVE==0:
            e=subprocess.run([COMP,p],capture_output=True,text=True)
            if e.returncode: return res+['EMIT']
            c=p[:-3]; open(c+'.c','w').write(e.stdout)
            cc=[['gcc-14','-O1','-fsanitize=address,undefined'],['gcc-14','-O3'],['clang','-O3'],['clang','-O1','-fsanitize=address,undefined']][seed//NATIVE%4]
            b=subprocess.run(cc+['-std=c17','-o',c,c+'.c'],capture_output=True,text=True)
            x=subprocess.run([c],capture_output=True,text=True) if not b.returncode else b
            for q in(c,c+'.c'): os.path.exists(q) and os.remove(q)
            if b.returncode or x.returncode: return res+['NATIVE '+(b.stderr+x.stderr)[:300]]
    elif not out.startswith('CRASH') and 'INTERNAL' not in out: os.remove(p); return res+['']
    else: return res+['!!']
    os.remove(p); return res+['native' if NATIVE and seed%NATIVE==0 else '']
os.makedirs('/dev/shm/fz',exist_ok=True)
import collections
C=collections.Counter(); 
for seed,o,bad,x in ThreadPoolExecutor(4).map(one,range(LO,HI)):
    C[(o,bad)]+=1; C[x[:6]]+=1
    if x not in('','native'): print(seed,o,x)
for k,v in C.most_common(): print(v,k)
