"""335組で気付けない欠陥のための、悪い例。全部断るのが正しい。python3 edge.py newlangc"""
import sys,subprocess
G='let g = Array<usize,4>{usize(1), usize(1), usize(1), usize(1)}; '
V='sum V { A(usize), B }\nstruct P { i: usize, j: usize }\nstruct T { d: HeapArray<usize>, n: usize }\n'
def go(s): return 'export(c) fn go(n: usize, c: bool) -> usize { '+s+' }\n'
Z='store(p, usize(0));'
B={
# 範囲の端
**{f'範囲の要素 {k}':f'fn f(a: span<write,usize>) -> unit {{ if (usize({k}) < len(a)) {{ store(element(a, usize({k})), usize(0)); }} else {{ unit }}; unit }}\n'+go(G+f'loan_write(g) {{ |z| f(array_span(z)) }}; loan_read(g) {{ |z| usize(9) / read(element(array_span(z), usize({k}))) }}') for k in range(4)},
**{f'部分の範囲 {k}':f'fn f(a: span<write,usize>) -> unit {{ loop (i = usize(0)) {{ if (i < len(a)) {{ store(element(a, i), usize(0)); continue(i + usize(1)); }} else {{ break unit; }} }} }}\n'+go(G+f'loan_write(g) {{ |z| f(subspan(array_span(z), usize(1), usize(2))) }}; loan_read(g) {{ |z| usize(9) / read(element(array_span(z), usize({k}))) }}') for k in (1,2)},
'範囲を関数へ渡して最後':'fn h(a: span<write,usize>) -> unit { if (usize(3) < len(a)) { store(element(a, usize(3)), usize(0)); } else { unit }; unit }\nfn f(a: span<write,usize>) -> unit { h(a) }\n'+go(G+'loan_write(g) { |z| f(array_span(z)) }; loan_read(g) { |z| usize(9) / read(element(array_span(z), usize(3))) }'),
# swap
**{f'swap {w}':'fn f(a: ref<write,usize>, b: ref<write,usize>) -> unit { swap(a, b); unit }\n'+go(f'let x = usize({x}); let y = usize({y}); loan_write(x) {{ |p| loan_write(y) {{ |q| f(p, q) }} }}; usize(9) / {w}') for w,x,y in (('x',1,0),('y',0,1))},
**{f'swap 片方は中 {w}':'fn f(a: ref<write,usize>) -> unit { let k = usize(0); loan_write(k) { |b| '+s+' }; unit }\n'+go('let x = usize(1); loan_write(x) { |p| f(p) }; usize(9) / x') for w,s in (('1つ目','swap(a, b);'),('2つ目','swap(b, a);'))},
**{f'swap struct {w}':'fn f(a: ref<write,P>, b: ref<write,P>) -> unit { swap(a, b); unit }\n'+go(f'let x = P {{ i: usize({x}), j: usize(1) }}; let y = P {{ i: usize({y}), j: usize(1) }}; loan_write(x) {{ |p| loan_write(y) {{ |q| f(p, q) }} }}; let k = {w}@i; usize(9) / k') for w,x,y in (('x',1,0),('y',0,1))},
# 出口
'return だけの出口':'fn f(c: bool) -> usize { if (c) { return usize(1); } else { return usize(0); } }\n'+go('let r = f(c); usize(9) / r'),
'最後がreturn':'fn f(c: bool) -> usize { if (c) { return usize(1); } else { unit }; return usize(0); }\n'+go('let r = f(c); usize(9) / r'),
'最後がreturn 引数':'fn f(c: bool, n: usize) -> usize { if (c) { return n; } else { unit }; return usize(0); }\n'+go('let r = if (n > usize(0)) { f(c, n) } else { usize(1) }; usize(9) / r'),
'くり返しのreturn':'fn f(n: usize) -> usize { loop (i = usize(0)) { if (i == n) { return usize(0); } else { unit }; if (i > usize(5)) { return usize(1); } else { unit }; continue(i + usize(1)); } }\n'+go('let r = f(n); usize(9) / r'),
'matchのreturn':'fn f(o: Option<usize>) -> usize { match o { None => { return usize(0); }, Some(t) => { return usize(1); }, } }\n'+go('let r = f(if (c) { Option<usize>::None } else { Option<usize>::Some(n) }); usize(9) / r'),
# 直和の種類
**{f'種類 {w}':f'fn f(c: bool, n: usize) -> V {{ {b} }}\n'+go('let w = f(c, n); match w { A(x) => { '+a+' }, B => { '+z+' }, }') for w,b,a,z in (
 ('returnで分かれる A','if (c) { return V::A(n); } else { unit }; V::B','x','usize(0) - usize(1)'),('returnで分かれる B','if (c) { return V::B; } else { unit }; V::A(n)','n - {x + usize(1)}'.replace('{x + usize(1)}','usize(1)'),'n'),('ifで','if (c) { V::A(n) } else { V::B }','x','usize(0) - usize(1)'),
 ('中身','if (c) { return V::A(usize(1)); } else { unit }; V::A(usize(0))','usize(9) / x','n'))},
# 返らない関数
'返らない関数の後':'fn f(a: ref<write,usize>) -> usize { store(a, usize(0)); loop (i = usize(0)) { continue(i); } }\n'+go('let x = usize(1); if (c) { let r = loan_write(x) { |p| f(p) }; unit } else { store2() }; usize(9) / n').replace('store2()','unit'),
'たまに返らない':'fn f(a: ref<write,usize>, c: bool) -> unit { store(a, usize(0)); if (c) { loop (i = usize(0)) { continue(i); } } else { unit } }\n'+go('let x = usize(1); loan_write(x) { |p| f(p, c) }; usize(9) / x'),
'止まるか書く':'fn f(a: ref<write,usize>, c: bool) -> unit { if (c) { assert(false); } else { store(a, usize(0)); }; unit }\n'+go('let x = usize(1); loan_write(x) { |p| f(p, c) }; usize(9) / x'),
# 書けるか：直和の中身の ref が生きている間に全体を書く
'中身のrefと全体':'fn f(a: ref<write,V>, p: ref<write,usize>) -> usize { store(a, V::B); read(p) }\n'+go('let v = V::A(n); loan_write(v) { |r| match r { A(p) => { f(r, p) }, B => { usize(0) }, } }'),
'中身のrefと全体 後で読む':'fn f(a: ref<write,V>) -> unit { store(a, V::B); unit }\n'+go('let v = V::A(n); loan_write(v) { |r| match r { A(p) => { f(r); read(p) }, B => { usize(0) }, } }'),
'中身のrefと全体 間接':'fn e(a: ref<write,V>) -> unit { store(a, V::B); unit }\nfn f(a: ref<write,V>) -> unit { e(a) }\n'+go('let v = V::A(n); loan_write(v) { |r| match r { A(p) => { f(r); store(p, usize(1)); usize(0) }, B => { usize(0) }, } }'),
'中身のrefと配列の要素':'fn f(a: ref<write,Array<V,2>>) -> unit { store(element(array_span(a), usize(0)), V::B); unit }\n'+go('let v = Array<V,2>{V::A(n), V::B}; loan_write(v) { |r| let e = element(array_span(r), usize(0)); match e { A(p) => { f(r); read(p) }, B => { usize(0) }, } }'),
'要素のrefと持ち主の入替え':'fn f(a: ref<write,T>) -> unit { match try_heap_array<usize>(usize(1)) { None => { unit }, Some(h) => { release_heap(replace(a@d, h)); unit }, } }\n'+go('match try_heap_array<usize>(usize(4)) { None => { usize(0) }, Some(h) => { let t = T { d: h, n: usize(1) }; let k = loan_write(t) { |z| let s = array_span(z@d); f(z); if (usize(0) < len(s)) { read(element(s, usize(0))) } else { usize(0) } }; let T { d: d, n: m } = t; release_heap(d); k }, }'),
'長さと持ち主の入替え':'fn f(a: ref<write,T>) -> unit { match try_heap_array<usize>(usize(1)) { None => { unit }, Some(h) => { release_heap(replace(a@d, h)); unit }, } }\n'+go('match try_heap_array<usize>(usize(4)) { None => { usize(0) }, Some(h) => { let t = T { d: h, n: usize(1) }; let k = loan_write(t) { |z| let l = len(array_span(z@d)); f(z); if (usize(2) < l) { read(element(array_span(z@d), usize(2))) } else { usize(0) } }; let T { d: d, n: m } = t; release_heap(d); k }, }'),
# 広い探しや本体を開く検査が要る関数の、効果と結果（断った試しの要約が残ると危ない）
**{f'2度目の試しの後 {w}':f'fn half(n: usize) -> usize {{ n / usize(2) }}\nfn f(a: ref<write,usize>, n: usize) -> usize {{ {b} }}\n'+go('let x = usize(1); let r = loan_write(x) { |p| f(p, n) }; let q = '+u+'; q') for w,b,u in (
 ('効果','let h = half(n); let k = n - h; store(a, usize(0)); k','usize(9) / x'),('結果','let h = half(n); if (n > usize(9)) { let k = n - h; return usize(0); } else { unit }; usize(1)','usize(9) / r'),
 ('結果の関係','let h = half(n); let k = n - h; if (n > usize(4)) { usize(6) } else { n }','n - r'),('広い','let h = half(n); let g = half(h); let k = n - g; let m = n - half(g); store(a, m - m); m','usize(9) / x'))},
# 来ない出口と来ない答え
**{f'来ない出口 {w}':f'fn half(n: usize) -> usize {{ n / usize(2) }}\nfn f(n: usize) -> usize {{ {b} }}\n'+go('let r = f(n); '+u) for w,b,u in (
 ('大小','let h = half(n); if (h > n) { return usize(1); } else { unit }; usize(0)','usize(9) / r'),('矛盾した枝の値','if (n < n) { usize(1) } else { usize(0) }','usize(9) / r'),('矛盾した枝だけreturn','if (n < n) { return usize(1); } else { unit }; n','usize(9) / r'),
 ('全部矛盾','if (n < n) { return usize(1); } else { unit }; if (n > usize(3)) { return usize(0); } else { unit }; usize(1)','usize(9) / r'))},
# くり返しで運ぶ値、特別なくり返し
'くり返しの中で効果':'fn f(a: ref<write,usize>, n: usize) -> unit { loop (i = usize(0)) { if (i < n) { store(a, usize(0)); continue(i + usize(1)); } else { break unit; } } }\n'+go('let x = usize(1); loan_write(x) { |p| f(p, n) }; usize(9) / x'),
'同じ関数を続けて違う数で':'fn f(n: usize) -> usize { if (n > usize(3)) { usize(1) } else { usize(0) } }\nfn g(n: usize) -> usize { let a = f(usize(9)); let b = f(n); usize(9) / b }\n'+go('g(n)'),
'前の関数で覚えた答え':'fn f(a: ref<write,usize>, n: usize) -> usize { store(a, n); n }\nfn g(n: usize) -> usize { let x = usize(1); let r = loan_write(x) { |p| f(p, usize(1)) }; usize(9) / x }\nfn h(n: usize) -> usize { let x = usize(1); let r = loan_write(x) { |p| f(p, n) }; usize(9) / x }\n'+go('let a = g(n); h(n)'),
}
def nd(u): return 'export(c) fn go(n: usize, c: bool) -> usize { match try_allocate_one<N>() { None => { usize(0) }, Some(g) => { let OneBacking { allocation: a, raw } = g; let s = into_slot<N>(raw); let d = lifetime_domain(); let p = loan_read(d) { |w| initialize(s, N { a: usize(1), b: usize(1) }, w) }; '+u+' let v = loan_exclusive_read(d) { |w| destroy(p, w) }; finalize_domain(d); deallocate(a, erase_slot<N>(v)); k }, } }\n'
W='let r = ref_from_ptr(write, p, w); store(r@a, usize(0));'
B|={'ptrの先へ書く':'struct N { a: usize, b: usize }\nfn f(p: ptr<N>, w: ref<read,LifetimeDomain>) -> unit { '+W+' unit }\n'+nd('loan_read(d) { |w| f(p, w) }; let k = loan_read(d) { |w| let r = ref_from_ptr(read, p, w); usize(9) / read(r@a) };'),
'ptrの先へ書く refが生きている':'struct N { a: usize, b: usize }\nfn f(q: ref<read,N>, p: ptr<N>, w: ref<read,LifetimeDomain>) -> unit { '+W+' unit }\n'+nd('let k = loan_read(d) { |w| let q = ref_from_ptr(read, p, w); f(q, p, w); usize(9) / read(q@a) };'),
'ptrの先へ書く 間接':'struct N { a: usize, b: usize }\nfn e(p: ptr<N>, w: ref<read,LifetimeDomain>) -> unit { '+W+' unit }\nfn f(p: ptr<N>, w: ref<read,LifetimeDomain>) -> unit { e(p, w) }\n'+nd('loan_read(d) { |w| f(p, w) }; let k = loan_read(d) { |w| let r = ref_from_ptr(read, p, w); usize(9) / read(r@a) };'),
'HeapArrayを貸して入れ替える':'fn f(a: ref<write,HeapArray<usize>>) -> unit { match try_heap_array<usize>(usize(1)) { None => { unit }, Some(h) => { release_heap(replace(a, h)); unit }, } }\n'+go('match try_heap_array<usize>(usize(4)) { None => { usize(0) }, Some(h) => { let t = T { d: h, n: usize(1) }; let k = loan_write(t) { |z| let l = len(array_span(z@d)); f(z@d); if (usize(2) < l) { read(element(array_span(z@d), usize(2))) } else { usize(0) } }; let T { d: d, n: m } = t; release_heap(d); k }, }'),
'くり返しの中のreturnの値':'fn f(n: usize) -> usize { loop (i = usize(0)) { if (i == usize(3)) { if (n > usize(7)) { return usize(0); } else { unit }; break usize(1); } else { unit }; continue(i + usize(1)); } }\n'+go('let r = f(n); usize(9) / r'),
'2つの出口の範囲':'fn f(c: bool, n: usize) -> usize { if (c) { return usize(5); } else { unit }; usize(1) }\n'+go('let r = f(c, n); let k = r - usize(5); k'),
'出口の大小が逆':'fn f(c: bool, n: usize) -> usize { if (c) { return n; } else { unit }; if (n > usize(9)) { usize(9) } else { n } }\n'+go('let r = f(c, n); r - n')}
def one(K,t): q=subprocess.run([K,'--check','/dev/stdin'],input=V+t,capture_output=True,text=True); return q.returncode,q.stderr.split('\n')[0].split(': ',1)[-1][:120]
if __name__=='__main__':
    bad=0
    for k,t in B.items():
        r,e=one(sys.argv[1],t); bad+=not r
        if not r: print('!!! 誤受理',k)
        elif len(sys.argv)>2: print(k,'|',e)
    print(len(B),'本 誤受理',bad)
