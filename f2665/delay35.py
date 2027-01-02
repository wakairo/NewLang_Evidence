"""持ち主の積の隣の欄（数）が、何周も遅れて範囲の外になる形（#2688 の候補が、隣の数を覚えるようになったため）。
持ち主3種 × 遅れ1〜6周 × 渡し方 × 読む所。小さい値だけの版（良）と、いつか9になる版（悪）の組。usage: delay35.py [-v] newlangc…"""
import sys,collections
from concurrent.futures import ThreadPoolExecutor
import run
S='struct N { v: u8, k: u8 }\n'
def P(kd,K):   # K個の数の欄
    fs=', '.join(f'k{i}: usize' for i in range(K)); a={'own':'y: ptr<N>, a: Allocation, d: LifetimeDomain','out':'y: ptr<N>, a: Allocation','heap':'h: HeapArray<u8>'}[kd]
    return S+f'struct T {{ {a}, {fs} }}\n'
def take(kd,K,o,n): return 'let T { '+{'own':f'y: y{n}, a: a{n}, d: d{n}','out':f'y: y{n}, a: a{n}','heap':f'h: h{n}'}[kd]+''.join(f', k{i}: k{i}_{n}' for i in range(K))+f' }} = {o}; '
def mk(kd,n,V): return 'T { '+{'own':f'y: y{n}, a: a{n}, d: d{n}','out':f'y: y{n}, a: a{n}','heap':f'h: h{n}'}[kd]+''.join(f', k{i}: {v}' for i,v in enumerate(V))+' }'
def end(kd,n):
    if kd=='heap': return f'release_heap(h{n}); '
    d=f'd{n}' if kd=='own' else 'x'; return f'let e{n} = loan_exclusive_read({d}) {{ |q| destroy(y{n}, q) }}; deallocate(a{n}, erase_slot<N>(e{n})); '+(f'finalize_domain(d{n}); ' if kd=='own' else '')
def fresh(kd,n,V,body,none):   # 新しい持ち主
    if kd=='heap': return f'match try_heap_array<u8>(usize(4)) {{ None => {{ {none} }}, Some(h{n}) => {{ {body} }}, }}'
    d=f'let d{n} = lifetime_domain(); ' if kd=='own' else ''; r=f'd{n}' if kd=='own' else 'x'
    return f'match try_allocate_one<N>() {{ None => {{ {none} }}, Some(g{n}) => {{ let OneBacking {{ allocation: a{n}, raw: w{n} }} = g{n}; let s{n} = into_slot<N>(w{n}); {d}let y{n} = loan_read({r}) {{ |q| initialize(s{n}, N {{ v: u8(1), k: u8(1) }}, q) }}; {body} }}, }}'
IX=lambda k,z:f'let m{z} = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(0) }}; let {z} = loan_read(m{z}) {{ |q| read(element(array_span(q), {k})) }}; '
def cases():
    for kd in('own','out','heap'):
        for D in range(1,7):
            for last,ok in(('usize(3)',1),('usize(1)',1),('usize(9)',0),('w9',0),('w1',1)):
                for how in('欄を送る','仮引数を送る','1つずつ増やす','2人で回す','新しい持ち主へ送る'):
                    for at in('周の中','出口の後'):
                        R=range(D); X='' if kd=='heap' else 'let x = lifetime_domain(); '; FX='' if kd=='heap' else 'finalize_domain(x); '
                        K=1 if how in('仮引数を送る','1つずつ増やす') else D
                        V0=['usize(1)']*K; use=IX('k0_1','v') if at=='周の中' else ''; post=take(kd,K,'r',8)+(IX('k0_8','z') if at=='出口の後' else 'let z = u8(1); ')+end(kd,8)+FX+'z'
                        n='u8(8)'
                        if how=='欄を送る':
                            nx=mk(kd,1,[f'k{i+1}_1' for i in range(D-1)]+[last]); L=f'loop (t = o, i = u8(0)) {{ {take(kd,K,"t",1)}{use}if (i < {n}) {{ continue({nx}, i + u8(1)); }} else {{ break {mk(kd,1,[f"k{i}_1" for i in R])}; }} }}'
                        elif how=='仮引数を送る':
                            ps=''.join(f', p{i} = usize(1)' for i in R); ns=''.join(', '+(f'p{i+1}' if i<D-1 else last) for i in R)
                            L=f'loop (t = o, i = u8(0){ps}) {{ {take(kd,K,"t",1)}{use}if (i < {n}) {{ continue({mk(kd,1,["p0"])}, i + u8(1){ns}); }} else {{ break {mk(kd,1,["k0_1"])}; }} }}'
                        elif how=='1つずつ増やす':
                            lim={1:'usize(3)',0:'usize(%d)'%(3+D)}[ok]; L=f'loop (t = o, i = u8(0)) {{ {take(kd,K,"t",1)}{use}let n1 = if (k0_1 < {lim}) {{ k0_1 + usize(1) }} else {{ k0_1 }}; if (i < {n}) {{ continue({mk(kd,1,["n1"])}, i + u8(1)); }} else {{ break {mk(kd,1,["n1"])}; }} }}'
                        elif how=='2人で回す':
                            nx=mk(kd,1,[f'k{i+1}_1' for i in range(D-1)]+[last]); ny=mk(kd,2,[f'k{i}_2' for i in R]); bk=mk(kd,1,[f'k{i}_1' for i in R])
                            L=f'loop (t = o, u = o2, i = u8(0)) {{ {take(kd,K,"t",1)}{take(kd,K,"u",2)}{use}if (i < {n}) {{ continue({ny}, {nx}, i + u8(1)); }} else {{ {end(kd,2)}break {bk}; }} }}'
                        else:
                            nx=mk(kd,5,[f'k{i+1}_1' for i in range(D-1)]+[last]); bk=mk(kd,1,[f'k{i}_1' for i in R])
                            L=f'loop (t = o, i = u8(0)) {{ {take(kd,K,"t",1)}{use}if (i < {n}) {{ '+fresh(kd,5,0,f'{end(kd,1)}continue({nx}, i + u8(1));',f'break {bk};')+f' }} else {{ break {bk}; }} }}'
                        if last in('w9','w1'):   # 5周目だけの値
                            if how=='1つずつ増やす': continue
                            q={'w9':'usize(9)','w1':'usize(0)'}[last]; L=L.replace('if (i < u8(8)) {','let %s = if (i == u8(5)) { %s } else { usize(1) }; if (i < u8(8)) {'%(last,q))
                        inner=f'let o = {mk(kd,0,V0)}; let r = {L}; {post}'
                        if how=='2人で回す': inner=fresh(kd,7,0,f'let o2 = {mk(kd,7,V0)}; {inner}',end(kd,0)+FX+'u8(0)')
                        t=P(kd,K)+f'export(c) fn go(c: bool, b: bool) -> u8 {{ {X}{fresh(kd,0,0,inner,FX+"u8(0)")} }}\nfn main() -> unit {{ unit }}\n'
                        yield (kd,how,D,at),ok,t
if __name__=='__main__':
    V='-v' in sys.argv; C=list(cases())
    for k in [a for a in sys.argv[1:] if a!='-v']:
        with ThreadPoolExecutor(4) as e: R=list(e.map(lambda x:run.run(k,x[2]),C))
        n=collections.Counter(); w=collections.Counter(); bad=0
        for (nm,ok,t),(q,l,g,r) in zip(C,R):
            n[('良' if ok else '悪')+('受理' if q==0 else '断る')]+=1; f=(not ok and q==0) or r not in('','動いた') or (q==0)!=(l==0); bad+=f
            if f: print('!!!',nm,ok,q,l,g,r[:80].replace('\n',' '))
            if q: w[('良 ' if ok else '悪 ')+nm[0]+' '+nm[1]+' '+g]+=1
        print(k,len(C),dict(n),'疑い',bad); [print('   ',a,b) for a,b in sorted(w.items()) if V or a[0]=='良']
