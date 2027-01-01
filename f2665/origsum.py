"""「結果は引数のどれかの写し」の印を、直和と struct で、呼ぶ側の使い方から崩す（choose の要約）。python3 origsum.py 基準 候補…
関数の本体 × 渡す物 × 使い方。正しいかは、動かして決める（添字の範囲外は ASan で止まる）"""
import sys,run,collections
from concurrent.futures import ThreadPoolExecutor
PRE='''struct C { data: HeapArray<u8>, tag: u8 }
sum U { V, S(C), T(C), }
fn endc(k: C) -> u8 { let C { data, tag } = k; release_heap(data); tag }
fn endu(k: U) -> u8 { match k { V => { u8(0) }, S(x) => { endc(x) }, T(x) => { endc(x) }, } }
fn setu(w: ref<write, C>, v: u8) -> unit { store(w@tag, v); }
fn exch(w: ref<write, C>, h: HeapArray<u8>) -> HeapArray<u8> { replace(w@data, h) }
fn same(k: U) -> U { k }
fn add(x: u8) -> u8 { if (x < u8(100)) { x + u8(1) } else { x } }
'''
SB='let ob = endu(b); '; SA='let oa = endu(a); '
M=lambda f:f'match a {{ V => {{ U::V }}, S(x) => {{ {f} }}, T(x) => {{ U::T(x) }}, }}'
OP='let C { data, tag } = x; '
B={'選ぶ':f'if (p) {{ {SB}a }} else {{ {SA}b }}','片方は空':f'if (p) {{ {SB}a }} else {{ {SA}{SB}U::V }}','a だけ':SB+'a','関数を通す':f'if (p) {{ {SB}same(a) }} else {{ {SA}same(b) }}',
'変種を替える':SB+M('U::T(x)'),'変種を替える 逆':SB+'match a { V => { U::V }, S(x) => { U::S(x) }, T(x) => { U::S(x) }, }','札を足す':SB+M(OP+'U::S(C { data: data, tag: add(tag) })'),'札を定数に':SB+M(OP+'U::S(C { data: data, tag: u8(9) })'),
'片方で札を定数に':f'if (p) {{ {SB}'+M(OP+'U::S(C { data: data, tag: u8(9) })')+f' }} else {{ {SA}b }}','その場で札を書く':SB+M('loan_write(x) { |w| setu(w, u8(9)) }; U::S(x)'),'条件つきで札を書く':SB+M('if (q) { loan_write(x) { |w| store(w@tag, u8(9)) } } else { unit }; U::S(x)'),
'配列を入れ替える':SB+M('match try_heap_array<u8>(usize(1)) { None => { unit }, Some(n) => { let old = loan_write(x) { |w| exch(w, n) }; release_heap(old) }, }; U::S(x)'),'片方で配列を入れ替える':SB+M('if (q) { match try_heap_array<u8>(usize(1)) { None => { unit }, Some(n) => { let old = loan_write(x) { |w| replace(w@data, n) }; release_heap(old) }, } } else { unit }; U::S(x)'),
'a と b を組む':'match a { V => { b }, S(x) => { match b { V => { U::S(x) }, S(y) => { let C { data: d1, tag: t1 } = x; let C { data: d2, tag: t2 } = y; release_heap(d2); U::S(C { data: d1, tag: t2 }) }, T(y) => { let o = endc(x); U::T(y) }, } }, T(x) => { '+SB+'U::T(x) }, }',
'早い return':f'if (p) {{ {SB}return a; }} else {{ unit }}; if (q) {{ {SA}{SB}return U::S2; }} else {{ unit }}; {SA}b'.replace('return U::S2;','return U::V;'),'早い return で定数':f'if (p) {{ {SB}return a; }} else {{ unit }}; {SA}'+'match b { V => { U::V }, S(x) => { let C { data, tag } = x; U::S(C { data: data, tag: u8(9) }) }, T(x) => { U::T(x) }, }',
'新しい物':f'if (p) {{ {SB}a }} else {{ match try_heap_array<u8>(usize(1)) {{ None => {{ {SA}b }}, Some(n) => {{ {SA}{SB}U::S(C {{ data: n, tag: u8(9) }}) }}, }} }}','長さの同じ新しい物':SB+M(OP+'let n = loan_read(data) { |r| len(array_span(r)) }; match try_heap_array<u8>(n) { None => { U::S(C { data: data, tag: tag }) }, Some(z) => { release_heap(data); U::S(C { data: z, tag: tag }) }, }'),
'札で分ける':SB+M('if (x@tag < u8(2)) { U::S(x) } else { U::T(x) }'),'札を絞る':SB+M(OP+'if (tag < u8(3)) { U::S(C { data: data, tag: tag }) } else { U::S(C { data: data, tag: u8(1) }) }'),
'くり返しで選ぶ':f'{SB}let t = match a {{ V => {{ u8(0) }}, S(x) => {{ let k = x@tag; let o9 = endc(x); k }}, T(x) => {{ let k = x@tag; let o9 = endc(x); k }}, }}; let u = loop (v = t, i = u8(0)) {{ if (i >= u8(3)) {{ break v; }} else {{ unit }}; continue(if (i == u8(1)) {{ add(v) }} else {{ v }}, i + u8(1)); }}; match try_heap_array<u8>(usize(8)) {{ None => {{ U::V }}, Some(n) => {{ U::S(C {{ data: n, tag: u }}) }}, }}',
'長さを札に':SB+M(OP+'let n = loan_read(data) { |r| len(array_span(r)) }; U::S(C { data: data, tag: if (n < usize(200)) { u8(n) } else { tag } })')}
# 渡す物（a、b）。h0 は長さ8、h1 は4、h2 は2
AR={'S8 S4':('U::S(C { data: h0, tag: u8(1) })','U::S(C { data: h1, tag: u8(2) })'),'S8 T4':('U::S(C { data: h0, tag: u8(1) })','U::T(C { data: h1, tag: u8(3) })'),'S4 V':('U::S(C { data: h1, tag: u8(3) })','{ release_heap(h0); U::V }'),'V S8':('{ release_heap(h1); U::V }','U::S(C { data: h0, tag: u8(2) })'),
'T4 S8':('U::T(C { data: h1, tag: u8(3) })','U::S(C { data: h0, tag: u8(7) })'),'分からない':('if (d) { U::S(C { data: h0, tag: u8(1) }) } else { U::T(C { data: h0, tag: u8(3) }) }','if (c) { U::S(C { data: h1, tag: u8(2) }) } else { release_heap(h1); U::V }'),
'分からない 札だけ':('U::S(C { data: h0, tag: if (d) { u8(1) } else { u8(3) } })','U::S(C { data: h1, tag: if (c) { u8(0) } else { u8(2) } })')}
IX=lambda h,i:f'loan_read({h}) {{ |r| read(element(array_span(r), {i})) }}'
T4='{ let t = Array<u8,4> { u8(1), u8(2), u8(3), u8(4) }; loan_read(t) { |r| read(element(array_span(r), usize(%s))) } }'
US={'長さ3':lambda:IX('data','usize(3)'),'長さ7':lambda:IX('data','usize(7)'),'札で配列':lambda:IX('data','usize(tag)'),'札で表':lambda:T4%'tag','引き算':lambda:T4%'{ u8(3) - tag }'}
L=[]
for bn,b in B.items():
  for an,(x,y) in AR.items():
    for un,u in US.items():
      arm=lambda on:'let C { data, tag } = z; '+(f'let v = {u()}; release_heap(data); v' if on else 'release_heap(data); u8(0)')
      for wh,(s,t) in {'両方で使う':(1,1),'S で使う':(1,0),'T で使う':(0,1)}.items():
        body=f'let a = {{ {x} }}; let b = {{ {y} }}; let k = choose(a, b, c, d); match k {{ V => {{ u8(0) }}, S(z) => {{ {arm(s)} }}, T(z) => {{ {arm(t)} }}, }}'
        for h,n in(('h1',4),('h0',8)): body=f'match try_heap_array<u8>(usize({n})) {{ None => {{ {"release_heap(h0); " if h=="h1" else ""}u8(0) }}, Some({h}) => {{ {body} }}, }}'
        L.append((f'{bn} / {an} / {un} / {wh}',PRE+f'fn choose(a: U, b: U, p: bool, q: bool) -> U {{ {b} }}\nexport(c) fn go(c: bool, d: bool) -> u8 {{ {body} }}\nfn main() -> unit {{ unit }}\n'))
if __name__=='__main__':
    ks=sys.argv[1:]; st=int(ks.pop()) if ks[-1].isdigit() else 1; G=L[::st]
    def one(g): return [run.run(k,g[1]) for k in ks]
    with ThreadPoolExecutor(4) as p: R=list(p.map(one,G))
    c=collections.Counter(); ex=collections.defaultdict(list)
    for (n,t),r in zip(G,R):
        c['本']+=1
        for i,(q,lb,g,w) in enumerate(r):
            c[f'{i} 受理']+=q==0; c[f'{i} {g}']+=q!=0
            if w.startswith('壊れた'): ex[f'{i} 誤受理'].append(n)
            elif w and w!='動いた': ex[f'{i} {w[:60]}'].append(n)
            if (q==0)!=(lb==0): ex[f'{i} 食い違い'].append(n)
            if i and q and r[0][0]==0: ex[f'{i} 失う {g}'].append(n)
            if i and q==0 and r[0][0]: ex[f'{i} 新しく通る {w}'].append(n)
    print(dict(c))
    for k,v in ex.items(): print('  ',k,len(v),v[:6])
