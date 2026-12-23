"""Random bodies that write two Arrays at unknown indices, in a helper, once or per iteration.
usage: arrfuzz.py BIN START N DIR"""
import random,subprocess,sys,itertools
from concurrent.futures import ThreadPoolExecutor
B,S,N,D=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
def idx(r): return r.choice(['i','i','j',0,1,2])
def val(r): return r.choice(['x','y',0,2,5,'r0','r1'])
def stm(r,d):
    k=r.randrange(9)
    if k<4: return ('put',r.choice('tv'),idx(r),val(r),r.random()<.5)
    if k==4: return ('get',r.choice(['r0','r1']),r.choice('tv'),idx(r))
    if k==5: return ('div',r.choice('tv'),r.choice([0,1,2]),r.random()<.4)
    if k==6: return ('at',r.choice('tv'),r.choice([0,1,2]),r.random()<.4)
    if d: return ('if',r.choice(['x < u8(3)','i < usize(1)','y == u8(0)']),blk(r,d-1),blk(r,d-1))
    return ('put','t','i','x',False)
def blk(r,d): return [stm(r,d) for _ in range(r.randrange(1,4))]
def ev(b,st):
    for s in b:
        k=s[0]; I=lambda e:st[e] if e in('i','j') else e
        if k=='put':
            if I(s[2])<3:
                v=st[s[3]] if isinstance(s[3],str) else s[3]
                a=st[s[1]]; old=a[I(s[2])]; a[I(s[2])]=v
                if s[4]: st['o']=old
        elif k=='get':
            if I(s[3])<3: st[s[1]]=st[s[2]][I(s[3])]
        elif k=='div':
            d=st[s[1]][s[2]]
            if d==0:
                if not s[3]: raise ZeroDivisionError
            else: st['o']=100//d
        elif k=='at':
            d=st[s[1]][s[2]]
            if d>=3:
                if not s[3]: raise ZeroDivisionError
            else: st['o']=st['v'][d]
        else:
            c={'x < u8(3)':st['x']<3,'i < usize(1)':st['i']<1,'y == u8(0)':st['y']==0}[s[1]]
            ev(s[2] if c else s[3],st)
def R(b,c=itertools.count):
    n=itertools.count(); 
    def add(e): return f"let o{next(n)}_ = 0;"
    def V(e): return e if e in('x','y') else (f"{e}v" if isinstance(e,str) else f"u8({e})")
    def I(e): return e if isinstance(e,str) else f"usize({e})"
    def G(e,t): return f"if ({e} < usize(3)) {{ {t} unit }} else {{ unit }};" if isinstance(e,str) else t
    def acc(e,m): 
        q=next(n); return f"let q{q} = {e}; loan_write(o) {{ |w| store(w, q{q}) }};"
    def one(s):
        k=s[0]; q=next(n)
        if k=='put':
            v=V(s[3]); pre=''
            if isinstance(s[3],str) and s[3][0]=='r': pre=f"let v{q} = {s[3]};"; v=f"v{q}"
            if s[4]: return pre+G(I(s[2]) if isinstance(s[2],str) else s[2], acc(f"replace(element({s[1]}, {I(s[2])}), {v})",0))
            return pre+G(s[2],f"store(element({s[1]}, {I(s[2])}), {v});")
        if k=='get': return G(s[3],f"let g{q} = read(element({s[2]}, {I(s[3])})); loan_write({s[1]}) {{ |w| store(w, g{q}) }};")
        if k=='div':
            t=acc(f"u8(100) / d{q}",0); h=f"let d{q} = read(element({s[1]}, {I(s[2])})); "
            return h+(f"if (u8(0) < d{q}) {{ {t} unit }} else {{ unit }};" if s[3] else t)
        if k=='at':
            t=acc(f"read(element(v, usize(d{q})))",0); h=f"let d{q} = read(element({s[1]}, {I(s[2])})); "
            return h+(f"if (d{q} < u8(3)) {{ {t} unit }} else {{ unit }};" if s[3] else t)
        return f"if ({s[1]}) {{ {R1(s[2])} unit }} else {{ {R1(s[3])} unit }};"
    def R1(b): return ' '.join(map(one,b))
    return R1(b)
A="ref<write, Array<u8, 3>>"
def prog(b,mode,init,cases,exp,flip):
    body="let o = u8(0); let r0 = u8(1); let r1 = u8(2); "
    sp="let t = array_span(a); let v = array_span(b); "
    p=f"let p = Array<u8, 3>{{{', '.join(f'u8({z})' for z in init[0])}}}; let q = Array<u8, 3>{{{', '.join(f'u8({z})' for z in init[1])}}};"
    ln=lambda s:(f"loan_write(p) {{ |a| loan_write(q) {{ |b| {s} }} }}" if not flip else f"loan_write(q) {{ |b| loan_write(p) {{ |a| {s} }} }}")
    t=""
    if mode=='loop':
        t+=f"fn s(b: {A}, i: usize, a: {A}, j: usize, x: u8, y: u8) -> u8 {{ {body} {sp} {R(b)} o }}\n"
        c="let o = u8(0); "+ln("loop (i = usize(0)) { if (i < n) { let g = s(b, i, a, j, x, y); loan_write(o) { |w| store(w, g) }; continue(i + usize(1)); } else { break unit; } }")+"; let g = o;"
    elif mode=='call':
        t+=f"fn s(b: {A}, i: usize, a: {A}, j: usize, x: u8, y: u8) -> u8 {{ {body} {sp} {R(b)} o }}\n"; c="let g = "+ln("s(b, n, a, j, x, y)")+";"
    else: c=body+"let i = n; "+ln(sp+R(b)+" unit")+"; let g = o;"
    end=' '.join(f"let k{o}{j} = loan_read({o}) {{ |r| read(element(array_span(r), usize({j}))) }}; assert(k{o}{j} == {o}{j});" for o in 'pq' for j in range(3))
    t+=f"fn f(n: usize, j: usize, x: u8, y: u8, e: u8, {', '.join(f'{o}{j}: u8' for o in 'pq' for j in range(3))}) -> unit {{ {p} {c} assert(g == e); {end} unit }}\n"
    t+="fn main() -> unit { "+' '.join(f"f(usize({n}), usize({j}), u8({x}), u8({y}), {', '.join(f'u8({z})' for z in e)});" for (n,j,x,y),e in zip(cases,exp))+" unit }\n"
    return t
def job(seed):
    r=random.Random(seed); b=blk(r,2); init=[[r.choice([1,2,2,5,0]) for _ in range(3)] for _ in 'pq']; fl=r.random()<.5; out=[]
    acc={}
    for mode in('direct','call','loop'):
        cs=[(n,r.randrange(5),r.choice([0,2,9]),r.choice([0,2,9])) for n in range(5)]; ex=[]; trap=False
        allc=[(n,j,x,y) for n in range(5) for j in(0,2,4) for x in(0,2,9) for y in(0,2,9)]
        def go(c):
            st=dict(i=c[0],j=c[1],x=c[2],y=c[3],t=list(init[0]),v=list(init[1]),r0=1,r1=2,o=0)
            if mode!='loop': ev(b,st); return [st['o']]+st['t']+st['v']
            g=0
            for i in range(c[0]): st.update(i=i,r0=1,r1=2,o=0); ev(b,st); g=st['o']
            return [g]+st['t']+st['v']
        for c in allc:
            try: go(c)
            except ZeroDivisionError: trap=True
        try: ex=[go(c) for c in cs]
        except ZeroDivisionError: ex=[]; 
        src=prog(b,mode,init,cs if ex else [],ex,fl); f=f"{D}/{seed}-{mode}"
        open(f+'.nl','w').write(src)
        k=subprocess.run([B,f+'.nl'],capture_output=True,timeout=60)
        why=k.stderr.decode().split('error')[-1][:70]
        c=subprocess.run([B,'--check',f+'.nl'],capture_output=True).returncode if k.returncode else 0
        acc[mode]=k.returncode==0
        if k.returncode==0:
            if trap: out.append((seed,mode,'UNSOUND')); continue
            open(f+'.c','wb').write(k.stdout)
            g=subprocess.run(['gcc-14','-std=c17','-O1','-Wall','-Wextra','-Werror',f+'.c','-o',f],capture_output=True)
            if g.returncode: out.append((seed,mode,'GCC',g.stderr[:200])); continue
            if subprocess.run([f],capture_output=True).returncode: out.append((seed,mode,'VALUE'))
            subprocess.run(['rm',f,f+'.c'])
        else:
            if c==0: out.append((seed,mode,'C17',why))
            elif not trap: out.append((seed,mode,'SAFE-REJECT',why))
    return out,acc
if __name__=='__main__':
    from collections import Counter
    n=Counter(); a=Counter(); keep=[]
    with ThreadPoolExecutor(3) as p:
        for o,ac in p.map(job,range(S,S+N)):
            for m,v in ac.items(): a[m]+=v
            for x in o: 
                n[x[2]+(':'+x[3] if x[2]=='SAFE-REJECT' else '')]+=1
                if x[2]!='SAFE-REJECT' or n[x[2]+':'+x[3]]<3: print(x)
    print(a,n)
