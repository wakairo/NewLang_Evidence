"""受け取った持ち主を、くり返しの中から返す関数（PR 2624 の passes_owner）の乱数。python3 ownret.py newlangc 種 本数 [基準]
retfuzz.py の動かし方（ASanと漏れの検査）を使う。返す物：受け取った d か e、受け取った struct 丸ごと、終わらせて作り直した物、借りている間"""
import sys,os,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../f2618'); import retfuzz as t
rd,ds=t.rd,t.ds
def gen(seed):
    r=random.Random(seed); T=t.T0; c=[0]; K=r.random()<.4; two=r.random()<.4 and not K
    def n(q): c[0]+=1; return f'{q}{c[0]}'
    ty='K' if K else 'LifetimeDomain'
    def kill(d,p,a): v=n('v'); return ds(d,p,v)+(f' deallocate({a}, erase_slot<P>({v}));' if a else '')
    plan=r.choice(['keep','dead','keep']) if not K else 'keep'; swap=two and r.random()<.3   # どの出口も同じ約束にするのが普通、たまに外す
    HA=plan=='dead' or swap or r.random()<.05; HB=plan=='dead' or not swap
    P=('n: usize, k: K, p: ptr<P>' if K else 'n: usize, d: LifetimeDomain, p: ptr<P>'+(', a: Allocation' if HA else ''))+((', e: LifetimeDomain, q: ptr<P>'+(', b: Allocation' if HB else '')) if two else '')
    def ex():
        q=r.random(); pl=plan if r.random()<.96 else r.choice(['keep','dead']); s=''
        if K:
            if q<.7: return 'return k;'
            if q<.8: v=n('v'); w=n('q'); return f'let K {{ d, a }} = k; '+ds('d','p',v)+f' let {w} = loan_read(d) {{ |w| initialize({v}, P {{ x: i, y: u8(1) }}, w) }}; return K {{ d: d, a: a }};'
            if q<.9: return 'let K { d, a } = k; return K { d: d, a: a };'
            return 'let K { d, a } = k; '+ds('d','p','v')+' finalize_domain(d); deallocate(a, erase_slot<P>(v)); return k;'
        x,y=('e','d') if swap!=(r.random()<.06 and two) else ('d','e')
        g={'d':('d','p','a'),'e':('e','q','b')}
        if two: s+=kill(*g[y])+f' finalize_domain({y}); '
        if r.random()<.3: s+=rd(*g[x][:2],n('z'))+' '
        if pl=='dead': s+=kill(*g[x])+' '
        if r.random()<.05 : s+=f'finalize_domain({x}); '
        if r.random()<.07 and pl=='dead': m=n('m'); return s+f'finalize_domain({x}); let {m} = lifetime_domain(); return {m};'
        return s+f'return {x};'
    A=(rd('d','p',n('z')) if not K and r.random()<.4 else '') if r.random()<.93 or K else kill('d','p','a')
    if K and r.random()<.4: A='let zz = loan_read(k@d) { |s| let r = ref_from_ptr(read, p, s); read(r@x) };' if r.random()<.5 else ''
    b=r.choice(['loop (i = usize(0)) {{ if (i < n) {{ {A} continue(i + usize(1)); }} else {{ {E1} }} }}',
     'loop (i = usize(0)) {{ if (i == n) {{ {E1} }} else {{ if (i < usize(3)) {{ {A} continue(i + usize(1)); }} else {{ {E2} }} }} }}',
     'loop (i = usize(0)) {{ {A} if (i == n) {{ {E1} }} else {{ unit }}; if (i > usize(2)) {{ {E2} }} else {{ unit }}; continue(i + usize(1)); }}',
     'let i = usize(1); if (n == usize(0)) {{ {E1} }} else {{ unit }}; loop (i = usize(0)) {{ {A} if (i > usize(2)) {{ {E2} }} else {{ unit }}; continue(i + usize(1)); }}',
     'loop (j = usize(0)) {{ loop (i = usize(0)) {{ if (i < n) {{ {A} continue(i + usize(1)); }} else {{ {E1} }} }} }}',
     'loop (i = usize(0)) {{ if (i < n) {{ continue(i + usize(1)); }} else {{ unit }}; let ov = if (i > usize(2)) {{ Option<usize>::Some(i) }} else {{ Option<usize>::None }}; match ov {{ None => {{ {E1} }}, Some(u) => {{ {E2} }}, }} }}'])
    T+=f'fn f({P}) -> {ty} {{ '+b.format(A=A,E1=ex(),E2=ex())+' }\n'; g='f'
    args=('n, k, p' if K else 'n, d, p'+(', a' if HA else ''))+(', e, q'+(', b' if HB else '') if two else '')
    if r.random()<.3: T+=f'fn g({P}) -> {ty} {{ '+(f'let w = f({args}); w' if r.random()<.5 else f'loop (i = usize(0)) {{ if (i < n) {{ continue(i + usize(1)); }} else {{ return f({args}); }} }}')+' }\n'; g='g'
    mk=lambda d,p,a,k: f'let OneBacking {{ allocation: {a}, raw: r{k} }} = g{k}; let e{k} = into_slot<P>(r{k}); let {d} = lifetime_domain(); let {p} = loan_read({d}) {{ |w| initialize(e{k}, P {{ x: n, y: u8(6) }}, w) }};'
    wd,wp,wa=('w','q','b') if swap else ('w','p','a'); u=''
    if K: call=f'let k = K {{ d: d, a: a }}; let w0 = {g}({args}); let K {{ d: w, a: aa }} = w0; '; wa='aa'
    else: call=f'let w = {g}({args}); '
    dead=(plan=='dead')!=(r.random()<.06)
    if not dead: u+=(rd(wd,wp,'z0') if r.random()<.5 else '')+kill(wd,wp,wa)
    elif r.random()<.08: u+=rd(wd,wp,'z0')
    u+=' finalize_domain(w);'
    if r.random()<.05: u+=' finalize_domain(d);'
    if two: fd=kill('d','p','a')+' finalize_domain(d);'; body=mk('d','p','a',1)+f' match try_allocate_one<P>() {{ None => {{ {fd} usize(0) }}, Some(g2) => {{ {mk("e","q","b",2)} {call}{u} n }}, }}'
    else: body=mk('d','p','a',1)+' '+call+u+' n'
    return T+f'export(c) fn go(n: usize) -> usize {{ match try_allocate_one<P>() {{ None => {{ usize(0) }}, Some(g1) => {{ {body} }}, }} }}\n'
t.gen=gen
if __name__=='__main__':
    import collections; from concurrent.futures import ProcessPoolExecutor
    K,s,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); base=sys.argv[4] if len(sys.argv)>4 else None; c=collections.Counter(); g={}
    with ProcessPoolExecutor(4) as ex:
        for seed,o,z,x in ex.map(t.one,[(K,base,s+i) for i in range(n)],chunksize=10):
            k=o if o[0]!='!' else o[:12]; c[k]+=1
            if base: c['基準も通す']+=z==0; c['基準だけ通す']+=z==0 and o.startswith('断る')
            if (o[0] in '!異' or len(sys.argv)>5 and sys.argv[5] in o) and g.setdefault(k,0)<2: g[k]+=1; print(seed,o); print(x)
    for k,v in c.most_common(30): print(v,k)
