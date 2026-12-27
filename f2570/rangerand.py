# 比較の相手の範囲、len の2回書き、左シフト、mN の -、usize と mN の変換を混ぜた関数の乱数（PR 2566）。答えは interp.py で出す。
#   python3 rangerand.py 開始 終了 mainのnewlangc 候補のnewlangc…     !!! は、危険なのに受理、Cにならない、Cの値の違い
import sys,random,itertools,collections,re,subprocess,tempfile,os
from concurrent.futures import ProcessPoolExecutor
from interp import M,R
def focus(r,T,lit):
    # 範囲の狭い b を作り、比べた a を、その範囲でちょうど通るかどうかの辺りで使う
    lo,hi=R[T]; W={'u8':'m8','i8':'u8','usize':'u8','u16':'u8','m8':'m8'}[T]
    if T=='m8':
        n=r.randrange(1,300); return f'let b = usize(x); let c = usize(y); if (c {r.choice(["<","<=","=="])} b) {{ let d = b - c; let e = m8(d); let h = -e; if (z < c) {{ let q = m8(z); let w = m8(c - z); return h; }} else {{ unit }} }} else {{ let w = m8(c - b); return w; }}; '
    k=r.randrange(0,7); m=r.choice([2,3,7,10,16]); c0=r.randrange(0,30)
    tight={'u8':(f'y % u8({m})',0,m-1),'i8':(f'y / i8({m})',-(128//m),127//m),'usize':(f'usize(u8(z % usize({m})))',0,m-1),'u16':(f'u16(u8(z % usize({m})))',0,m-1)}[T]
    e,l,h=tight; pre=f'let b0 = {e}; '; b='b0'
    if T=='i8' and r.random()<.5: pre=f'let b0 = y % i8({m}); '; l,h=1-m,m-1
    if k==1: pre+=f'let b1 = b0 + {T}({c0}); '; b='b1'; l+=c0; h+=c0
    if k==2 and l>=0: pre+=f'let b1 = b0 * {T}(3); '; b='b1'; l*=3; h*=3
    if k==3: q=r.randrange(0,3); pre+=(f'let b1 = b0 << usize({q}); ' if T in('u8','u16') else f'let b1 = b0; '); b='b1'; l,h=(l<<q,h<<q) if T in('u8','u16') else (l,h)
    if k==4: pre+=f'let b1 = if (x == {T}(9)) {{ b0 }} else {{ {T}({c0}) }}; '; b='b1'; l=min(l,c0); h=max(h,c0)
    if k==5 and T=='usize': pre+='let b1 = len(s) % usize(9); '; b='b1'; l,h=0,8
    if k==6: pre+=f'let b1 = g(b0, b0); '; b='b1'
    o=r.choice(['<','<=','>','>=','==','!=']); arm=r.random()<.5; sw=r.random()<.5
    real=o if not arm else {'<':'>=','<=':'>','>':'<=','>=':'<','==':'!=','!=':'=='}[o]
    A={'<':(lo,h-1),'<=':(lo,h),'>':(l+1,hi),'>=':(l,hi),'==':(l,h),'!=':(lo,hi)}[real]
    t=f'x {o} {b}' if not sw else f'{b} {dict(zip(["<","<=",">",">=","==","!="],[">",">=","<","<=","==","!="]))[o]} x'
    d=r.choice([0,0,0,1,-1,2]); w=r.random()
    if w<.35 and A[1]<hi: use=f'x + {T}({max(lo,min(hi,hi-A[1]+d))})'
    elif w<.7 and A[0]>lo: use=f'x - {T}({max(lo,min(hi,A[0]-lo+d))})'
    elif w<.8 and A[1]>0: use=f'x * {T}({max(1,min(hi,hi//A[1]+d))})'
    elif w<.9 and T in('u8','u16') and A[1]>0: n=(hi//(A[1]+1)).bit_length(); use=f'{T}(1) << usize(x)'
    else: use=f'x - {b}'
    X=f'let r1 = {use}; r1'; Y='x'
    if r.random()<.3: X=f'loop (i = u8(0), j = x) {{ if (i < u8(2)) {{ let r1 = {use.replace("x","j",1) if use[0]=="x" else use}; continue(i + u8(1), {r.choice(["j","x",b,"r1"])}); }} else {{ break j; }} }}'
    return pre+f'let r0 = if ({t}) {{ {X if not arm else Y} }} else {{ {Y if not arm else X} }}; '
def gen(seed):
    r=random.Random(seed); T=r.choice(['u8','u8','u8','i8','usize','usize','u16','m8']); G=[0]
    def nm(): G[0]+=1; return f'v{G[0]}'
    lits={'u8':[0,1,2,3,5,7,8,16,100,127,200,254,255],'i8':[-128,-127,-100,-3,-1,0,1,2,5,100,126,127],'usize':[0,1,2,3,4,8,20,2**64-2,2**64-1],'u16':[0,1,2,255,256,300,65535],'m8':[0,1,7,128,255]}
    def lit(t): return f'{t}({r.choice(lits[t])})'
    def at(V,t):
        c=[n for n,k in V if k==t]; S=[n for n,k in V if k=='span']
        if t=='usize' and S and r.random()<.4: return f'len({r.choice(S)})'
        return r.choice(c[-4:]+c) if c and r.random()<.8 else lit(t)
    def ex(V,t,d=0):
        k=r.random(); o=r.random()
        if k<.25: return at(V,t)
        if k<.4:
            f=r.choice([x for x in('u8','usize','u16','i8') if x!=t] if t!='m8' else ['usize'])
            return f'{t}({at2(V,f)})'
        if k<.55 and t in('u8','u16'): return f'{at(V,t)} {r.choice(["<<","<<",">>"])} {at(V,"usize") if o<.4 else "usize(%d)"%r.randrange(0,9)}'
        if k<.6 and t=='m8': return f'-{at(V,t)}'
        if k<.68 and d<1: return f'if ({cond(V)}) {{ {ex(V,t,1)} }} else {{ {ex(V,t,1)} }}'
        return f'{at(V,t)} {r.choice(["+","-","+","-","*","/","%"])} {at(V,t)}'
    def at2(V,t):
        a=at(V,t); return a if not re.fullmatch(r'\w+\(-?\d+\)',a) else r.choice([n for n,k in V if k==t] or [a])
    def cond(V):
        t=r.choice([T]*3+['usize','u8']); a,b=at(V,t),at(V,t); o=r.choice(['<','<=','>','>=','<','<=','==','!=']) if t!='m8' else r.choice(['==','!='])
        c=f'{a} {o} {b}'
        if r.random()<.12: c+=f' {r.choice(["&&","||"])} {at(V,t)} {r.choice(["==","!="])} {at(V,t)}'
        return c
    def body(V,d,end):
        s=''; V=list(V)
        for _ in range(r.randint(1,4)):
            k=r.random(); t=r.choice([T,T,T,'usize','u8','m8'])
            if k<.42: n=nm(); s+=f'let {n} = {ex(V,t)}; '; V.append((n,t))
            elif k<.6: s+=f'if ({cond(V)}) {{ unit }} else {{ {end(V)} }}; '
            elif k<.66: s+=f'let q{G[0]} = {cond(V)}; assert(q{G[0]}); '; G[0]+=1
            elif k<.74:
                S=[n for n,k2 in V if k2=='span']; n=r.choice(S+[nm()]); a=r.choice(S)
                s+=r.choice([f'let {n} = {a}; ',f'let {n} = if ({cond(V)}) {{ {a} }} else {{ {r.choice(S)} }}; ',f'let {n} = if (usize(1) <= len({a})) {{ subspan({a}, usize(1), len({a}) - usize(1)) }} else {{ {a} }}; ']); V.append((n,'span'))
            elif k<.8: n=nm(); s+=f'let {n} = read(element({r.choice([n2 for n2,k2 in V if k2=="span"])}, {at(V,"usize")})); '; V.append((n,'u8'))
            elif k<.87 and d<2: n=nm(); t=T; s+=f'let {n} = if ({cond(V)}) {{ {body(V,d+1,end)}{at(V,t)} }} else {{ {ex(V,t,1)} }}; '; V.append((n,t))
            elif k<.93 and d<1:
                n,i,j=nm(),nm(),nm(); W=V+[(i,'usize'),(j,T)]
                e2=lambda X: f'break {at(X,T)};' if r.random()<.6 else 'return '+lit(T)+';'
                s+=f'let {n} = loop ({i} = usize(0), {j} = {at(V,T)}) {{ if ({i} < {r.choice(["usize(3)",at(V,"usize")])}) {{ {body(W,d+1,e2)}continue({i} + usize(1), {ex(W,T,1)}); }} else {{ break {j}; }} }}; '; V.append((n,T))
            elif k<.97: n=nm(); s+=f'let {n} = g({at(V,T)}, {at(V,T)}); '; V.append((n,T))
        return s
    ret=lambda V:'return '+lit(T)+';'
    gb=body([('a',T),('b',T),('s','span')],1,ret) if 0 else ''
    c=f'{r.choice("ab")} {r.choice(["<","<=","==","!="])} {r.choice(["a","b",lit(T)])}'
    g=f'fn g(a: {T}, b: {T}) -> {T} {{ if ({c}) {{ {r.choice(["a","b"])} {r.choice(["+","-","*"])} {r.choice(["a","b",lit(T)])} }} else {{ {r.choice(["a","b",lit(T)])} }} }}\n'
    V=[('x',T),('y',T),('z','usize'),('s','span'),('t','span')]
    if seed%4: b=focus(r,T,lit)
    else: b=body(V,0,ret)
    n=[m for m in re.findall(r'let (v\d+) = ',b)]
    return T,g+f'fn f(x: {T}, y: {T}, z: usize, s: span<read,u8>, t: span<read,u8>) -> {T} {{ {b}{r.choice(["x","y"])} }}\n'
VAL={'u8':[0,1,2,3,7,8,100,127,128,200,253,254,255],'i8':[-128,-127,-100,-2,-1,0,1,2,5,100,126,127],'usize':[0,1,2,3,4,7,8,9,255,2**64-2,2**64-1],'u16':[0,1,2,8,254,255,256,300,65534,65535],'m8':[0,1,7,127,128,255]}
SP=[([],[]),([5],[1,2,3]),([0,255,3,8],[7]),([1]*9,[2]*20)]
def lt(v): return f'{v[1]}({v[0]})'
def chk(k,t,x=('--check',)):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/i.nl','w').write(t); q=subprocess.run([k,*x,d+'/i.nl'],capture_output=True,text=True); m=re.search(r'\[([\w-]+)\]',q.stderr); return ('OK' if not q.returncode else 'CRASH' if q.returncode<0 else m[1] if m else '?'),q.stdout
def one(a):
    seed,K=a; T,t=gen(seed); main='fn main() -> unit { unit }\n'; r=[chk(k,t+main)[0] for k in K]; note=''
    if 'OK' in r[1:]:
        m=M(t); vals=[]
        for x,y,z,(s,u) in itertools.product(VAL[T],VAL[T],[0,1,3,8,2**64-1],SP):
            A=[(x,T),(y,T),(z,'usize'),[(e,'u8') for e in s],[(e,'u8') for e in u]]; A[3]=s; A[4]=u; v=m.run('f',A)
            if v[0]=='危険': note=f'!!! 危険 x={x} y={y} z={z} s={s} t={u}: {v[1]}'; break
            if v[0]=='値': vals.append((x,y,z,s,u,v[1]))
        if not note and seed%RUN==0 and vals:
            rr=random.Random(seed); L=rr.sample(vals,min(4,len(vals)))
            arr=lambda n,s:f'let {n} = Array<u8,{max(1,len(s))}>{{{", ".join(f"u8({e})" for e in (s or [0]))}}}; '
            b=''.join('{ '+arr('p',s)+arr('q',u)+f'loan_read(p) {{ |i| loan_read(q) {{ |j| let c = subspan(array_span(i), usize(0), usize({len(s)})); let d = subspan(array_span(j), usize(0), usize({len(u)})); let w = f({T}({x}), {T}({y}), usize({z}), c, d); assert(w == {T}({v[0]})); unit }} }} }}; ' for x,y,z,s,u,v in L)
            with tempfile.TemporaryDirectory() as d:
                k=K[1]; st,c=chk(k,t+f'fn main() -> unit {{ {b}unit }}\n',())
                if st!='OK': note='呼ぶと断る '+st if st!='V1-BACKEND-UNSUPPORTED' else '!!! Cにならない'
                else:
                    open(d+'/o.c','w').write(c)
                    for fl in(['-O1','-fsanitize=undefined','-fno-sanitize-recover=all'],['-O3']):
                        q=subprocess.run(['gcc-14','-std=c17','-Wall','-Wno-unused',*fl,d+'/o.c','-o',d+'/x'],capture_output=True,text=True)
                        if q.returncode or q.stderr: note='!!! 組み立て '+q.stderr[:150]; break
                        q=subprocess.run([d+'/x'],capture_output=True,text=True)
                        if q.returncode: note='!!! 値の違い '+q.stderr[:100]; break
                    else: note='動いて一致'
    return seed,T,r,note
RUN=int(os.environ.get('RUN','5'))
if __name__=='__main__':
    a,b=map(int,sys.argv[1:3]); K=sys.argv[3:]; C=collections.Counter(); D=collections.Counter()
    with ProcessPoolExecutor(4) as ex:
        for s,T,r,n in ex.map(one,((i,K) for i in range(a,b)),chunksize=16):
            C[tuple('受理' if x=='OK' else 'CRASH' if x=='CRASH' else '拒否' for x in r)]+=1; D[n[:14]]+=1
            for x in r[1:2]: D['診断 '+x]+=1
            if '!!!' in n or 'CRASH' in r: print(s,T,r,n)
            if r[0]=='OK' and r[1]!='OK': print('後退',s,T,r)
    print(dict(C)); print(D.most_common(16))
if __name__=='__main__' and 'PRINT' in os.environ: print(gen(a)[1])
