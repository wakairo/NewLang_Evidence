"""腕の中で、持ち主を運ぶ名前つきの直和を match する（PR 2673 の a44759d1）。外側の腕 × 直和 × 内側の終わらせ方。python3 nest73.py newlangc…"""
import sys,run,collections
from concurrent.futures import ThreadPoolExecutor
L=[]
PRE='''struct J { n: u8, b: HeapArray<u8> }
sum H { E, F(HeapArray<u8>), }
sum S { E, F(J), }
sum D { G(J), F(J), }
sum C { N, Y(u8), }
sum X { E, F(LifetimeDomain), }
struct DK { life: LifetimeDomain, n: u8 }
sum Z { E, F(DK), }
'''
OUT={'heap':('match try_heap_array<u8>(usize(2)) {{ None => {{ {m} u8(0) }}, Some(o) => {{ {b} }}, }}','release_heap(o); '),
'copy':('match {{ if (c) {{ C::Y(u8(1)) }} else {{ C::N }} }} {{ N => {{ {m} u8(0) }}, Y(o) => {{ {b} }}, }}',''),
'owner':('match {{ S::F(J {{ n: u8(1), b: g1 }}) }} {{ E => {{ {m} u8(0) }}, F(o) => {{ {b} }}, }}','let J { n: on, b: ob } = o; release_heap(ob); '),
'loop':('loop (i = u8(0)) {{ if (i >= u8(1)) {{ break u8(7); }} else {{ unit }}; let r = {{ {b} }}; break r; }}',''),
'alloc':('match try_allocate_one<u32>() {{ None => {{ {m} u8(0) }}, Some(o) => {{ {b} }}, }}','let OneBacking { allocation: oa, raw: ow } = o; deallocate(oa, ow); ')}
KIND={'X':('X::F(g0)','finalize_domain(p); ','finalize_domain(x); ','loan_read(p) { |r| u8(1) }'),
'Z':('Z::F(DK { life: g0, n: u8(1) })','let DK { life: q, n: k } = p; finalize_domain(q); ','','p@n'),
'H':('H::F(g0)','release_heap(p); ','release_heap(x); ','loan_read(p) { |r| read(element(array_span(r), usize(1))) }'),
'S':('S::F(J { n: u8(1), b: g0 })','let J { n: k, b: q } = p; release_heap(q); ','let J { n: kx, b: qx } = x; release_heap(qx); ','loan_read(p) { |r| read(element(array_span(r@b), usize(1))) }'),
'D':('if (d) { D::F(J { n: u8(1), b: g0 }) } else { D::G(J { n: u8(2), b: g0 }) }','let J { n: k, b: q } = p; release_heap(q); ','','loan_read(p) { |r| read(element(array_span(r@b), usize(1))) }')}
for on,(o,oe) in OUT.items():
  for kn,(mk,rel,relx,rdp) in KIND.items():
    eb=rel if kn=='D' else ''; et='G(p)' if kn=='D' else 'E'; 
    def drop(v): return f'match {v} {{ {et} => {{ {eb}}}, F(p) => {{ {rel}}}, }}; '.replace('{ }','{ unit }').replace('; }','; unit }')
    M=lambda a,b,pre='',post='':f'{pre}let z = match s {{ {et} => {{ {a} }}, F(p) => {{ {b} }}, }}; {post}z'
    ok=lambda v:rel+v
    V={'良 正しい':M(eb+'u8(1)',f'let v = {rdp}; {rel}v',post=oe),
    '良 外を先に終える':M(eb+'u8(1)',rel+'u8(2)',pre=oe),
    '良 腕の中で外を終える':M(eb+oe+'u8(1)',rel+oe+'u8(2)'),
    '悪 漏れ 内側':M(eb+'u8(1)','u8(2)',post=oe),
    '悪 二重':M(eb+'u8(1)',rel+rel.replace('k,','k2,').replace('b: q','b: q2').replace('life: q, n: k','life: q2, n: k2')+'u8(2)',post=oe),
    '悪 後で使う':M(eb+'u8(1)',f'{rel}let v = {rdp}; v',post=oe),
    '悪 直和を2回':M(eb+'u8(1)',rel+'u8(2)',post=oe+drop('s')),
    '悪 match しない':f'{oe}u8(3)'}
    if oe:
        V['悪 外を片方だけ終える']=M(eb+oe+'u8(1)',rel+'u8(2)'); V['悪 外を2回']=M(eb+'u8(1)',rel+oe+'u8(2)',post=oe); V['悪 外を忘れる']=M(eb+'u8(1)',rel+'u8(2)')
        if on in('heap','owner'):
            ov='o' if on=='heap' else None
            if ov: V['悪 外の中身を入れ違え']=M(eb+'u8(1)',('release_heap(o); ' )+'u8(2)',post='release_heap(o); ')
    if kn=='Z': V={k:v.replace('let v = p@n','let v = u8(1)') for k,v in V.items() if k!='悪 後で使う'}
    if eb: V['悪 漏れ もう片方']=M('u8(1)',rel+'u8(2)',post=oe)
    # 内側で組み直して返す
    V['良 返して終える']=f'let y = match s {{ {et} => {{ {("D::G(p)" if kn=="D" else kn+"::E")} }}, F(p) => {{ {kn}::F(p) }}, }}; {drop("y")}{oe}u8(4)'
    V['悪 返して忘れる']=f'let y = match s {{ {et} => {{ {("D::G(p)" if kn=="D" else kn+"::E")} }}, F(p) => {{ {kn}::F(p) }}, }}; {oe}u8(4)'
    if kn!='D': V['悪 空と偽る']=f'let y = match s {{ E => {{ {kn}::E }}, F(p) => {{ {kn}::E }}, }}; {drop("y")}{oe}u8(4)'
    for vn,b in V.items():
      for wh in('腕の外で作る','腕の中で作る'):
        mks=f'let s = {mk}; '
        x=o.format(m=drop('s') if wh=='腕の外で作る' else ('finalize_domain(g0);' if kn in 'XZ' else 'release_heap(g0);'),b=(mks if wh=='腕の中で作る' else '')+b)
        if wh=='腕の外で作る': x=mks+x
        g1=on=='owner'
        t=f'match try_heap_array<u8>(usize(2)) {{ None => {{ {"release_heap(g1); " if g1 else ""}u8(0) }}, Some(g0) => {{ {x} }}, }}'
        if kn in 'XZ': t=f'let g0 = lifetime_domain(); {x}'
        if g1: t=f'match try_heap_array<u8>(usize(2)) {{ None => {{ {"finalize_domain(g0); " if 0 else ""}u8(0) }}, Some(g1) => {{ {t} }}, }}'
        L.append((f'{on} {kn} {vn[2:]} {wh}',vn[0],PRE+f'fn f(c: bool, d: bool) -> u8 {{ {t} }}\nexport(c) fn go(c: bool, d: bool) -> u8 {{ let x = f(d, c); f(c, d) }}\nfn main() -> unit {{ unit }}\n'))
if __name__=='__main__':
    V='-v' in sys.argv
    for k in [a for a in sys.argv[1:] if a[0]!='-']:
        with ThreadPoolExecutor(4) as p: R=list(p.map(lambda g: run.run(k,g[2]),L))
        by=collections.Counter(); bad=collections.defaultdict(list); dg=collections.Counter()
        for (n,ok,t),(q,lb,g,r) in zip(L,R):
            by[ok+('受理' if q==0 else '断る')]+=1
            if ok=='悪' and (q==0 or lb==0): bad['誤受理 '+r[:4]].append(n)
            elif r and r!='動いた': bad['!!! '+r[:200]].append(n)
            elif (q==0)!=(lb==0): bad['食い違い'].append(n)
            if q: dg[ok+' '+g]+=1
            if V and q and ok=='良': print(n,ok,q,lb,g,r[:40])
        print('##',k,len(L),dict(by),dg.most_common(12))
        for a,b in bad.items(): print('  ',a,len(b),b[:14])
