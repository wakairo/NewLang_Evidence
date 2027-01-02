"""HeapArray と Storage を受け取る関数の、2〜5段の呼出し（#2596 段3の前）。
heap：持ち主を渡す、取り替える、終える、返す。span と ref を、取り替える配列、別の配列、同じ配列から渡す。長さは確かめた後、呼出しをはさんで使う。
kit：Allocation と Storage の組を、入れ違え、置く型の大きさ違い、途中で終える、返す。バイトを書いて読む。
prog(種) は偶数が heap、奇数が kit。stage35.py の集合 heap:種:本数。"""
import random
BAG='struct Bag { data: HeapArray<u8>, tag: u8 }\n'
WP='w: ref<write,Bag>, z: ref<write,Bag>, s: span<read,u8>, t: span<write,u8>, i: usize, c: bool'
class H:
    def __init__(s,r): s.r=r; s.n=0; s.look=[]; s.swap=[]; s.own=[]
    def k(s): s.n+=1; return s.n
    def sp(s,V): return s.r.choice(V)
    # V：span、O：読んだ値、N：配列の持ち主、W：取り替えられる Bag の ref
    def body(s,left,V,O,N,W,ret):
        r=s.r; n=s.k(); a=r.random(); go=lambda V2=None,O2=None,N2=None:s.body(left-1,V2 or V,O2 or O,N if N2 is None else N2,W,ret)
        if left<=0: return ret(O,N)
        RV=V; WV=[v for v in V if v[1]]; x=r.choice(V)[0]; ix=r.choice(('i','i','usize(0)','usize(5)'))
        if a<.16:   # 長さを確かめ、間に呼び、使う
            mid=s.call(V,W,n) if s.look and r.random()<.7 else ''
            return f'let o{n} = if ({ix} < len({x})) {{ {mid}read(element({x}, {ix})) }} else {{ u8(0) }}; '+go(O2=O+[f'o{n}'])
        if a<.28 and WV: y=r.choice(WV)[0]; return f'if ({ix} < len({y})) {{ store(element({y}, {ix}), {r.choice(O+["u8(2)","u8(250)"])}) }} else {{ unit }}; '+go()
        if a<.36: return f'store(w@tag, {r.choice(O+["u8(3)"])}); '+go()
        if a<.42: return f'let o{n} = read(w@tag); '+go(O2=O+[f'o{n}'])
        if a<.52: return f'let v{n} = array_span(w@data); '+go(V2=V+[(f'v{n}',True)]*2)
        if a<.68 and s.look: return s.call(V,W,n)+go(O2=O+[f'q{n}'])
        if a<.86 and N:
            y=r.choice(N); M=[m for m in N if m!=y]; b=r.random()
            if b<.3: return f'release_heap({y}); '+go(N2=M)
            if b<.6: return f'let h{n} = replace(w@data, {y}); '+go(N2=M+[f'h{n}'])
            if b<.8 and s.swap: return f'let h{n} = {r.choice(s.swap[-2:])}({s.args(V)}, {y}); '+go(N2=M+[f'h{n}'])
            if M and s.own: z=r.choice(M); return f'let h{n} = {r.choice(s.own[-2:])}({y}, {z}, {ix}, c); '+go(N2=[m for m in M if m!=z]+[f'h{n}'])
        if a<.87 and O: o=r.choice(O); return f'let a{n} = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; let j{n} = loan_read(a{n}) {{ |ar| read(element(array_span(ar), usize({o}))) }}; '+go()
        if a<.95:   # w と z が別だと思って使う：札の値か、取替えの後の長さ
            p,q=r.sample(['w','z'],2); mid=f'store({q}@tag, u8(250)); ' if r.random()<.6 or not s.look else f'let g{n} = {r.choice(s.look[-3:])}({s.args(V,(q,q) if r.random()<.6 else (q,p))}); '
            if r.random()<.5 or not N: return f'store({p}@tag, u8(1)); {mid}let o{n} = read({p}@tag); let a{n} = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; let bv{n} = loan_read(a{n}) {{ |ar| read(element(array_span(ar), usize(o{n}))) }}; '+go(O2=O+[f'bv{n}'])
            y=r.choice(N); M=[m for m in N if m!=y]
            return f'let m{n} = len(array_span({p}@data)); let h{n} = replace({q}@data, {y}); let bv{n} = if (usize(3) < m{n}) {{ let y{n} = array_span({p}@data); read(element(y{n}, usize(3))) }} else {{ u8(0) }}; '+go(N2=M+[f'h{n}'],O2=O+[f'bv{n}'])
        if a<.97: return f'let n{n} = len({x}); if (n{n} > usize(2)) {{ let k{n} = subspan({x}, usize(1), usize(2)); let o{n} = read(element(k{n}, usize(1))); unit }} else {{ unit }}; '+go()
        return go()
    def args(s,V,P=None):
        P=P or s.r.choice((('w','z'),('w','z'),('z','w'),('w','w')))
        WV=[v[0] for v in V if v[1]]; t=s.r.choice(WV); q=s.r.choice([v[0] for v in V])
        return f'{P[0]}, {P[1]}, {q}, {t}, {s.r.choice(("i","usize(0)","usize(3)"))}, c'
    def call(s,V,W,n): return f'let q{n} = {s.r.choice(s.look[-3:])}({s.args(V)}); '
def rel(O,N,r): return ''.join(f'release_heap({n}); ' for n in N)+(r.choice(O) if O and r.random()<.7 else 'u8(1)')
def heap(r):
    g=H(r); D=BAG; V0=[('s',False),('t',True)]
    def one(O,N):
        t=''.join(f'release_heap({n}); ' for n in N[:-1]); return t+N[-1] if N else None
    for i in range(r.randint(2,5)):
        k=r.random()
        if k<.4 or not g.look: D+=f'fn l{i}({WP}) -> u8 {{ '+g.body(r.randint(1,4),V0,[],[],['w'],lambda O,N:rel(O,N,r))+' }\n'; g.look.append(f'l{i}')
        else:
            def ret(O,N):
                if N: x=r.choice(N); return ''.join(f'release_heap({n}); ' for n in N if n!=x)+x
                return 'NOHEAP'
            if k<.75: b=g.body(r.randint(1,5),V0,[],['n'],['w'],ret); nm=f'sw{i}'; sig=WP+', n: HeapArray<u8>'
            else:
                # 持ち主2つから1つを返す。Bag は無い
                y=r.sample(['x','y'],2); b=f'release_heap({y[0]}); {y[1]}' if r.random()<.5 or not g.own else f'let z = {r.choice(g.own)}({y[0]}, {y[1]}, i, c); z'
                if r.random()<.4: b=f'let e = loan_read({y[1]}) {{ |q| let v = array_span(q); if (i < len(v)) {{ read(element(v, i)) }} else {{ u8(0) }} }}; '+b
                if r.random()<.3: b=f'if (c) {{ {b} }} else {{ release_heap(y); x }}'
                nm=f'm{i}'; sig='x: HeapArray<u8>, y: HeapArray<u8>, i: usize, c: bool'
            if 'NOHEAP' in b: continue
            D+=f'fn {nm}({sig}) -> HeapArray<u8> {{ {b} }}\n'; (g.swap if nm[0]=='s' else g.own).append(nm)
    sz=[r.choice((1,4,4,8,8)) for _ in range(3)]; E=lambda:r.choice(('array_span(w@data)','array_span(z@data)','array_span(q)','array_span(q)'))
    S=E(); b='let B = Bag { data: xx, tag: u8(0) }; let cc = Bag { data: xq, tag: u8(0) }; let T = Array<u8,4> { u8(1), u8(2), u8(3), u8(4) }; '.replace('B =','bb =').replace('T =','tt ='); ix=r.choice((0,3,5,7))
    tspan=r.choice(('array_span(w@data)','array_span(z@data)','array_span(q)','array_span(q)')); A=f'{r.choice(("w, z","w, z","z, w","w, w"))}, {S}, {tspan}, usize({ix}), c'; left=['yy','zz']; t=''
    for j in range(r.randint(1,3)):
        k=r.random()
        if k<.5 and g.swap and left: y=left.pop(0); nn=f'r{j}'; t+=f'let {nn} = loan_write(tt) {{ |q| loan_write(bb) {{ |w| loan_write(cc) {{ |z| '+(f'let pre = array_span(w@data); let ret{j} = {r.choice(g.swap)}({A}, {y}); '+(f'let uu = read(element(pre, usize(0))); ' if r.random()<.3 else '')+f'ret{j}')+' } } }; '; left.append(nn)
        elif k<.7 and g.own and len(left)>1: x,y=r.sample(left,2); nn=f'r{j}'; t+=f'let {nn} = {r.choice(g.own)}({x}, {y}, usize({ix}), c); '; left=[n for n in left if n not in(x,y)]+[nn]
        else: t+=f'let o{j} = loan_write(tt) {{ |q| loan_write(bb) {{ |w| loan_write(cc) {{ |z| {r.choice(g.look)}({A}) }} }} }}; '
        if left and r.random()<.5: n=r.choice(left); t+=f'let p{j} = loan_read({n}) {{ |q| read(element(array_span(q), usize({r.choice((0,0,0,0,3))}))) }}; '
        if r.random()<.4: t+=f'let d{j} = loan_read(bb) {{ |q| read(element(array_span(q@data), usize({r.choice((0,0,0,3))}))) }}; '
    end='let Bag { data, tag } = bb; release_heap(data); let Bag { data: dc, tag: tc } = cc; release_heap(dc); '+''.join(f'release_heap({n}); ' for n in left)+'u8(1)'
    m=f'match try_heap_array<u8>(usize({sz[0]})) {{ None => {{ u8(0) }}, Some(xx) => {{ match try_heap_array<u8>(usize({sz[1]})) {{ None => {{ release_heap(xx); u8(0) }}, Some(yy) => {{ match try_heap_array<u8>(usize({sz[2]})) {{ None => {{ release_heap(xx); release_heap(yy); u8(0) }}, Some(zz) => {{ match try_heap_array<u8>(usize(4)) {{ None => {{ release_heap(xx); release_heap(yy); release_heap(zz); u8(0) }}, Some(xq) => {{ {b}{t}{end} }}, }} }}, }} }}, }} }}, }}'
    return D+f'export(c) fn go(c: bool) -> u8 {{ {m} }}\nfn main() -> unit {{ unit }}\n'
KIT='struct Big { a: usize, b: usize }\nstruct Mid { a: u64 }\nstruct Low { a: u8 }\nstruct Kit { room: Allocation, raw: Storage }\nstruct Duo { a: Allocation, b: Storage, c: Allocation, d: Storage }\n'
VAL={'Big':'Big { a: usize(1), b: usize(2) }','Mid':'Mid { a: u64(3) }','Low':'Low { a: u8(4) }'}; SIZE={'Big':16,'Mid':8,'Low':1}
def kit(r):
    D=KIT; end=[]; keep=[]; duo=[]; c=[0]
    def nm(): c[0]+=1; return c[0]
    main=r.choice(('Big','Big','Mid','Low'))
    def work(P,inside=True):   # P：[確保, 置場] の組。中を使う
        t=''
        for _ in range(r.randint(0,2)):
            p=r.choice(P); n=nm(); k=r.random(); ty=main if r.random()<.93 else r.choice(('Big','Mid','Low'))
            if k<.35: t+=f'let p{n} = into_slot<{ty}>({p[1]}); let w{n} = erase_slot<{ty}>(p{n}); '; p[1]=f'w{n}'
            elif k<.7: t+=f'let d{n} = lifetime_domain(); let p{n} = into_slot<{ty}>({p[1]}); let r{n} = loan_read(d{n}) {{ |e| initialize(p{n}, {VAL[ty]}, e) }}; let e{n} = loan_exclusive_read(d{n}) {{ |e| destroy(r{n}, e) }}; let w{n} = erase_slot<{ty}>(e{n}); finalize_domain(d{n}); '; p[1]=f'w{n}'
            elif r.random()<.1 or not inside: t+=f'let v{n} = loan_read({p[1]}) {{ |e| if (i < storage_len(e)) {{ storage_write_byte(e, i, byte(u8(7))); u8(storage_read_byte(e, i)) }} else {{ u8(0) }} }}; '
            if r.random()<.25 and keep:
                n=nm(); t+=f'let k{n} = {r.choice(keep[-2:])}(Kit {{ room: {p[0]}, raw: {p[1]} }}, i, c); let Kit {{ room: a{n}, raw: s{n} }} = k{n}; '; p[0],p[1]=f'a{n}',f's{n}'
        return t
    def shut(p,f=None):
        if end and r.random()<.7: return f'let z{nm()} = {r.choice(end[-2:])}(Kit {{ room: {p[0]}, raw: {p[1]} }}, i, c); '
        return f'deallocate({p[0]}, {p[1]}); '
    def both(P,t):
        if r.random()<.12: P[0][1],P[1][1]=P[1][1],P[0][1]
        if duo and r.random()<.5:
            a,b=r.sample(P,2); return t+f'let z{nm()} = {r.choice(duo[-2:])}(Duo {{ a: {a[0]}, b: {a[1]}, c: {b[0]}, d: {b[1]} }}, i, c); '
        r.shuffle(P); return t+shut(P[0])+(work([P[1]]) if r.random()<.3 else '')+shut(P[1])
    for i in range(r.randint(2,5)):
        k=r.random()
        if k<.35 or not end: p=['room','raw']; t=work([p]); D+=f'fn g{i}(k: Kit, i: usize, c: bool) -> u8 {{ let Kit {{ room, raw }} = k; {t}{shut(p)}u8(1) }}\n'; end.append(f'g{i}')
        elif k<.65:
            p=['room','raw']; t=work([p]); D+=f'fn v{i}(k: Kit, i: usize, c: bool) -> Kit {{ let Kit {{ room, raw }} = k; {t}Kit {{ room: {p[0]}, raw: {p[1]} }} }}\n'; keep.append(f'v{i}')
        else:
            P=[['a','b'],['c1','d']]; t=work(P); t=both(P,t); D+=f'fn w{i}(k: Duo, i: usize, c: bool) -> u8 {{ let Duo {{ a, b, c: c1, d }} = k; {t}u8(1) }}\n'; duo.append(f'w{i}')
    T=[main if r.random()<.85 else r.choice(('Big','Mid','Low')) for _ in 'xy']; P=[['xo','xs'],['yo','ys']]; t=work(P,False) if r.random()<.5 else ''; t=both(P,t)
    L=lambda n,o,s:f'let OneBacking {{ allocation: {o}, raw: {s} }} = {n}; '
    m=f'match try_allocate_one<{T[0]}>() {{ None => {{ u8(0) }}, Some(x) => {{ {L("x","xo","xs")}match try_allocate_one<{T[1]}>() {{ None => {{ deallocate(xo, xs); u8(0) }}, Some(y) => {{ {L("y","yo","ys")}{t}u8(1) }}, }} }}, }}'
    return D+f'export(c) fn go(c: bool, i: usize) -> u8 {{ {m} }}\nfn main() -> unit {{ unit }}\n'
def prog(seed): r=random.Random(seed); return (kit if seed%2 else heap)(r)
if __name__=='__main__':
    import sys; print(prog(int(sys.argv[1])))
