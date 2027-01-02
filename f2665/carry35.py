"""組み直した持ち主の積が、番号は同じで、隣のCopyの欄だけ違うまま渡る所の表（第35回、mainの誤受理から）。
持ち主3種 × 欄6種 × 渡る所 × 変え方。初めの値と変えた後の値で、正しい例と誤りの例を組にする。
usage: carry35.py [-v] newlangc…   誤りの例の受理、ASan+UBSanで壊れた物が「!!!」。-v で断った良い例も出す"""
import sys,collections
from concurrent.futures import ThreadPoolExecutor
import run
# 欄：型、値の作り方（小さい／大きい）、添字にする式
S='struct N { v: u8, k: u8 }\nstruct Q { a: u8, k: usize }\nsum S { P, R }\nsum V { E, F(usize) }\n'
FK={'数':('usize','usize(1)','usize(9)','usize(K)'.replace('usize(K)','K')),
 'bool':('bool','true','false','if (K) { usize(1) } else { usize(9) }'),
 '同じ数':('usize','j0','usize(9)','if (j0 < usize(4)) { K } else { usize(0) }'),
 '札':('S','S::P','S::R','match K { P => { usize(1) }, R => { usize(9) }, }'),
 '直和の中身':('V','V::F(usize(1))','V::F(usize(9))','match K { E => { usize(0) }, F(z) => { z }, }'),
 'Option':('Option<u8>','Option<u8>::Some(u8(1))','Option<u8>::Some(u8(9))','match K { None => { usize(0) }, Some(z) => { usize(z) }, }'),
 '積':('Q','Q { a: u8(0), k: usize(1) }','Q { a: u8(0), k: usize(9) }','K@k')}
class O:
    """持ち主。make(値)->前置き文と式、take(o,n)->ほどく文、mk(n,値)->組み直す式、end(n)"""
    def __init__(s,k,ty): s.k=k; s.ty=ty
    def dec(s):
        return {'own':f'struct T {{ y: ptr<N>, a: Allocation, d: LifetimeDomain, k: {s.ty} }}\n','out':f'struct T {{ y: ptr<N>, a: Allocation, k: {s.ty} }}\n','heap':f'struct T {{ h: HeapArray<u8>, k: {s.ty} }}\n'}[s.k]
    def take(s,o,n): return 'let T { '+{'own':f'y: y{n}, a: a{n}, d: d{n}, k: k{n}','out':f'y: y{n}, a: a{n}, k: k{n}','heap':f'h: h{n}, k: k{n}'}[s.k]+f' }} = {o}; '
    def mk(s,n,v): return 'T { '+{'own':f'y: y{n}, a: a{n}, d: d{n}, k: {v}','out':f'y: y{n}, a: a{n}, k: {v}','heap':f'h: h{n}, k: {v}'}[s.k]+' }'
    def end(s,n):
        if s.k=='heap': return f'release_heap(h{n}); '
        d='d%s'%n if s.k=='own' else 'x'
        return f'let e{n} = loan_exclusive_read({d}) {{ |q| destroy(y{n}, q) }}; deallocate(a{n}, erase_slot<N>(e{n})); '+(f'finalize_domain(d{n}); ' if s.k=='own' else '')
    def prog(s,fs,v,body):
        pre='let x = lifetime_domain(); '; fx='finalize_domain(x); '
        if s.k=='heap': return S+s.dec()+fs+f'export(c) fn go(c: bool, b: bool) -> u8 {{ match try_heap_array<u8>(usize(4)) {{ None => {{ u8(0) }}, Some(h0) => {{ let j0 = if (c) {{ usize(1) }} else {{ usize(2) }}; let o = {s.mk(0,v)}; {body} }}, }} }}\nfn main() -> unit {{ unit }}\n'
        d='let d0 = lifetime_domain(); ' if s.k=='own' else ''; r='d0' if s.k=='own' else 'x'
        return S+s.dec()+fs+f'export(c) fn go(c: bool, b: bool) -> u8 {{ match try_allocate_one<N>() {{ None => {{ u8(0) }}, Some(g) => {{ let OneBacking {{ allocation: a0, raw: w0 }} = g; let s0 = into_slot<N>(w0); {pre}{d}let y0 = loan_read({r}) {{ |q| initialize(s0, N {{ v: u8(1), k: u8(1) }}, q) }}; let j0 = if (c) {{ usize(1) }} else {{ usize(2) }}; let o = {s.mk(0,v)}; {body.replace("FX",fx)} }}, }} }}\nfn main() -> unit {{ unit }}\n'
def cases():
    for kd in('own','out','heap'):
        for fk,(ty,lo,hi,ix) in FK.items():
            o=O(kd,ty)
            for al,(v0,v1,ok) in {'1→9':(lo,hi,0),'9→1':(hi,lo,1),'1→1':(lo,lo,1)}.items():
                for how in('ほどく','replace','欄の貸出し'):
                    if fk=='同じ数' and al=='9→1': continue
                    def ch(src,n,res):   # src を変えて res に束ねる
                        if how=='ほどく': return o.take(src,n)+f'let {res} = {o.mk(n,v1)}; '
                        if how=='replace': return f'let t{n} = loan_write({src}) {{ |w| replace(w@k, {v1}) }}; let {res} = {src}; '
                        return f'loan_write({src}) {{ |w| store(w@k, {v1}) }}; let {res} = {src}; '
                    use=lambda r: o.take(r,8)+f'let j = {ix.replace("K","k8")}; let m = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(0) }}; let z = loan_read(m) {{ |q| read(element(array_span(q), j)) }}; '+o.end(8)+('' if kd=='heap' else 'FX')+'z'
                    mt='T'; par=', x: LifetimeDomain' if 0 else ''
                    W={
                     '腕(if)':f'let r = if (c) {{ {ch("o",1,"p")}p }} else {{ o }}; ',
                     '腕(if)両方':f'let r = if (c) {{ {ch("o",1,"p")}p }} else {{ {ch("o",2,"p")}p }}; ',
                     '腕(match)':f'let r = match if (c) {{ S::P }} else {{ S::R }} {{ P => {{ {ch("o",1,"p")}p }}, R => {{ o }}, }}; ',
                     'まとまり':f'let r = {{ {ch("o",1,"p")}p }}; ',
                     'break':f'let r = loop (i = u8(0), t = o) {{ if (i < u8(2)) {{ {ch("t",1,"p")}break p; }} else {{ break t; }} }}; ',
                     'break（後の周）':f'let r = loop (t = o, i = u8(0)) {{ if (i < u8(2)) {{ {ch("t",1,"p")}continue(p, i + u8(1)); }} else {{ break t; }} }}; ',
                     'break（腕で2つ）':f'let r = loop (t = o, i = u8(0)) {{ if (i < u8(2)) {{ if (c) {{ {ch("t",1,"p")}break p; }} else {{ continue(t, i + u8(1)); }} }} else {{ break t; }} }}; ',
                     '入れ子のbreak':f'let r = loop (t = o, i = u8(0)) {{ if (i < u8(2)) {{ let p0 = loop (u = t, l = u8(0)) {{ if (l < u8(2)) {{ {ch("u",1,"p")}break p; }} else {{ break u; }} }}; continue(p0, i + u8(1)); }} else {{ break t; }} }}; ',
                     '入れ子のcontinue':f'let r = loop (t = o, i = u8(0)) {{ if (i < u8(2)) {{ let p0 = loop (u = t, l = u8(0)) {{ if (l < u8(2)) {{ {ch("u",1,"p")}continue(p, l + u8(1)); }} else {{ break u; }} }}; continue(p0, i + u8(1)); }} else {{ break t; }} }}; ',
                     '内で変え、内のbreakをすぐ外へ':f'let r = loop (t = o, i = u8(0)) {{ let p0 = loop (u = t, l = u8(0)) {{ if (c) {{ {ch("u",1,"p")}break p; }} else {{ break u; }} }}; break p0; }}; ',
                     '周の中の腕の合流':f'let r = loop (t = o, i = u8(0)) {{ let p0 = if (c) {{ {ch("t",1,"p")}p }} else {{ t }}; if (i < u8(2)) {{ continue(p0, i + u8(1)); }} else {{ break p0; }} }}; ',
                     'くり返しの外の物を中で':f'loop (i = u8(0)) {{ if (i < u8(2)) {{ loan_write(o) {{ |w| store(w@k, {v1}) }}; continue(i + u8(1)); }} else {{ break unit; }} }}; let r = o; ',
                     '包んでbreak':f'let r0 = loop (t = o, i = u8(0)) {{ if (i < u8(2)) {{ {ch("t",1,"p")}break G::Got(p); }} else {{ break G::Got(t); }} }}; match r0 {{ No => {{ u8(0) }}, Got(r) => {{ USE }}, }}',
                     '包んで腕':f'let r0 = if (c) {{ {ch("o",1,"p")}G::Got(p) }} else {{ G::Got(o) }}; match r0 {{ No => {{ u8(0) }}, Got(r) => {{ USE }}, }}',
                     '後の周でさらに合流':f'let r0 = loop (t = o, i = u8(0)) {{ if (i < u8(2)) {{ {ch("t",1,"p")}continue(p, i + u8(1)); }} else {{ break t; }} }}; let r = if (b) {{ {o.take("r0",3)}{o.mk(3,"k3")} }} else {{ r0 }}; ',
                     '後の周で、次のくり返しへ':f'let r0 = loop (t = o, i = u8(0)) {{ if (i < u8(2)) {{ {ch("t",1,"p")}continue(p, i + u8(1)); }} else {{ break t; }} }}; let r = loop (t = r0, i = u8(0)) {{ if (i < u8(2)) {{ continue(t, i + u8(1)); }} else {{ break t; }} }}; ',
                     '偶数の周だけ変える':f'let r = loop (t = o, i = u8(0), f = b) {{ if (i < u8(3)) {{ if (f) {{ {ch("t",1,"p")}continue(p, i + u8(1), false); }} else {{ continue(t, i + u8(1), true); }} }} else {{ break t; }} }}; ',
                     '変えて戻して変える':f'let r = loop (t = o, i = u8(0)) {{ if (i < u8(2)) {{ {ch("t",1,"p")}{o.take("p",4)}let p4 = {o.mk(4,v0)}; {ch("p4",5,"p5")}continue(p5, i + u8(1)); }} else {{ break t; }} }}; ',
                     '外の持ち主を中で変えて外へ':f'let r = loop (t = o, i = u8(0)) {{ if (i < u8(2)) {{ let p0 = loop (l = u8(0), u = t) {{ if (l < u8(2)) {{ if (c) {{ {ch("u",1,"p")}continue(l + u8(1), p); }} else {{ continue(l + u8(1), u); }} }} else {{ break u; }} }}; continue(p0, i + u8(1)); }} else {{ break t; }} }}; ',
                     'もう1度積に入れてbreak':f'let r1 = loop (t = Z {{ i: o, m: u8(0) }}, i = u8(0)) {{ let Z {{ i: t2, m }} = t; {ch("t2",1,"p")}break Z {{ i: p, m: m }}; }}; let Z {{ i: r, m: m9 }} = r1; ',
                    }
                    for w,t in W.items():
                        if w=='くり返しの外の物を中で' and how!='欄の貸出し': continue
                        g=('sum G { Got(T), No }\n' if 'G::' in t else '')+('struct Z { i: T, m: u8 }\n' if 'Z {' in t else '')
                        body=t.replace('USE',use('r')) if 'USE' in t else t+use('r')
                        # 腕で選ぶ、後の周で変わる、の全部で、変えた値も初めの値も来得る
                        both=w in('偶数の周だけ変える','外の持ち主を中で変えて外へ','腕(if)','腕(match)','break（腕で2つ）','内で変え、内のbreakをすぐ外へ','周の中の腕の合流','包んで腕')
                        yield (kd,fk,w,how,al),(ok and not(both and v0==hi)),o.prog(g,v0,body)
                    F={'関数の結果':(f'fn h(o: T, c: bool) -> T {{ {ch("o",1,"p")}p }}\n','let r = h(o, c); '),
                       '関数の早いreturn':(f'fn h(o: T, c: bool) -> T {{ if (c) {{ {ch("o",1,"p")}return p; }} else {{ unit }}; o }}\n','let r = h(o, c); '),
                       'くり返しの中のreturn':(f'fn h(o: T, c: bool) -> T {{ loop (t = o, i = u8(0)) {{ if (c) {{ {ch("t",1,"p")}return p; }} else {{ if (i < u8(2)) {{ continue(t, i + u8(1)); }} else {{ break t; }} }} }} }}\n','let r = h(o, c); '),
                       '後の周でreturn':(f'fn h(o: T, c: bool) -> T {{ loop (t = o, i = u8(0)) {{ if (i < u8(2)) {{ {ch("t",1,"p")}continue(p, i + u8(1)); }} else {{ return t; }} }} }}\n','let r = h(o, c); '),
                       '関数の中のくり返しのbreak':(f'fn h(o: T, c: bool) -> T {{ let r = loop (t = o, i = u8(0)) {{ if (i < u8(2)) {{ {ch("t",1,"p")}continue(p, i + u8(1)); }} else {{ break t; }} }}; r }}\n','let r = h(o, c); '),
                       '関数をくり返しの各周で':(f'fn h(o: T, c: bool) -> T {{ {ch("o",1,"p")}p }}\n','let r = loop (t = o, i = u8(0)) { if (i < u8(2)) { let p = h(t, c); continue(p, i + u8(1)); } else { break t; } }; '),
                       '関数をくり返しで':(f'fn h(o: T, c: bool) -> T {{ {ch("o",1,"p")}p }}\n','let r = loop (t = o, i = u8(0)) { if (i < u8(2)) { let p = h(t, c); break p; } else { break t; } }; ')}
                    for w,(f,t) in F.items():
                        if 'j0' in f: continue
                        yield (kd,fk,w,how,al),(ok and not(w in('関数の早いreturn','くり返しの中のreturn') and v0==hi)),o.prog(f,v0,t+use('r'))
if __name__=='__main__':
    V='-v' in sys.argv; C=[c for c in cases() if V or c[0][1] in('数','bool','積','同じ数')]   # 直和とOptionの欄は、持ち主の積に書けない（PRODUCT-MEMBER-TYPE）
    for k in [a for a in sys.argv[1:] if a!='-v']:
        with ThreadPoolExecutor(4) as e: R=list(e.map(lambda x:run.run(k,x[2]),C))
        n=collections.Counter(); why=collections.Counter(); bad=collections.Counter(); ls=collections.Counter()
        for (nm,ok,t),(q,l,g,r) in zip(C,R):
            n[('良' if ok else '悪')+('受理' if q==0 else '断る')]+=1
            if (q==0)!=(l==0): print('食い違い',nm,g)
            if not ok and q==0: bad[nm[:1]+nm[2:4]]+=1; why[r.split(' ')[0]]+=1; (V or sum(bad.values())<40) and print('!!! 誤受理',nm,r[:60].replace('\n',' '))
            elif r not in('','動いた'): print('!!! 動かして違う',nm,r[:100])
            if ok and q: ls[(nm[0],nm[2],nm[3],g)]+=1
            if not ok and q: why['悪 '+g]+=1
        print(k,len(C),dict(n)); print(' 誤受理の所',dict(bad)); print(' 理由',why.most_common(12)); print(' 断った良い例',len(ls),ls.most_common(60 if V else 14))
