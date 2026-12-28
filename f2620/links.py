import subprocess,sys
G=lambda b:'export(c) fn go(n: usize, m: usize, c: bool) -> usize { '+b+' }\n'
H=lambda b:G('match try_heap_array<usize>(usize(4)) { None => { usize(0) }, Some(h) => { match try_heap_array<usize>(usize(1)) { None => { release_heap(h); usize(0) }, Some(g) => { '+b+' }, } }, }')
T='struct T { d: HeapArray<usize>, n: usize }\n'
f="fn f(a: ref<read,usize>, n: usize) -> usize { read(a) }\n"
f2="fn f(a: span<read,usize>, n: usize) -> usize { len(a) }\n"
ex={
'死んだ要素 引数の中で入替え':T+f+H('let t = T { d: h, n: n }; let k = loan_write(t) { |z| if (usize(0) < len(array_span(z@d))) { f(element(array_span(z@d), usize(0)), { release_heap(replace(z@d, g)); usize(1) }) } else { release_heap(g); usize(0) } }; let T { d: d, n: q } = t; release_heap(d); k'),
'死んだspan 引数の中で入替え':T+f2+H('let t = T { d: h, n: n }; let k = loan_write(t) { |z| f(array_span(z@d), { release_heap(replace(z@d, g)); usize(1) }) }; let T { d: d, n: q } = t; release_heap(d); k'),
'書く貸出し中に読む':"fn f(a: ref<write,usize>, b: ref<read,usize>) -> usize { store(a, usize(0)); usize(9) / read(b) }\n"+G('let x = usize(1); loan_write(x) { |p| f(p, p) }'),
}
S='struct S { r: ref<read,usize>, k: usize }\n'
ex|={'refの欄を替える':S+"fn f(a: ref<write,S>, b: ref<read,usize>) -> unit { store(a@r, b) }\n"+G('let x = usize(1); let y = usize(0); loan_read(x) { |p| loan_read(y) { |q| let s = S { r: p, k: n }; loan_write(s) { |w| f(w, q) }; usize(9) / read(s@r) } }'),
'refの欄の先へ書く':'struct S { r: ref<write,usize>, k: usize }\n'+"fn f(a: ref<read,S>) -> unit { store(read(a@r), usize(0)) }\n"+G('let x = usize(1); loan_write(x) { |p| let s = S { r: p, k: n }; loan_read(s) { |w| f(w) }; usize(9) / read(p) }'),
'ptrの欄を替える':'struct N { next: Option<ptr<N>>, a: usize }\n'+"fn f(a: ref<write,N>) -> unit { store(a@next, Option<ptr<N>>::None) }\n"+G('let s = N { next: Option<ptr<N>>::None, a: usize(1) }; loan_write(s) { |w| f(w) }; usize(9) / s@a'),
'Storageを貸す':"fn f(a: ref<write,Allocation>) -> unit { unit }\n"+G('n'),
'入口 assert':"fn f(n: usize) -> usize { assert(n > usize(3)); usize(9) / n }\n"+G('f(n)'),
'入口 main':"fn f(n: usize) -> usize { usize(9) / n }\nfn main() -> i32 { let k = f(usize(0)); i32(0) }\n",
'入口 ref 2つ':"export(c) fn go(a: ref<write,usize>, b: ref<read,usize>) -> usize { store(a, usize(1)); let k = read(b); store(a, usize(0)); usize(9) / k }\n",
'入口 span':"export(c) fn go(a: span<read,usize>) -> usize { read(element(a, usize(0))) }\n",
'入口 持ち主':"export(c) fn go(a: HeapArray<usize>) -> usize { len(array_span(a)) }\n"}
N='struct N { next: Option<ptr<N>>, a: usize }\n'
ex|={'つなぎを持つ構造体の数を書く':N+"fn f(a: ref<write,N>) -> unit { store(a@a, usize(0)) }\n"+G('let s = N { next: Option<ptr<N>>::None, a: usize(1) }; loan_write(s) { |w| f(w) }; usize(9) / s@a'),
'つなぎの種類を替える':N+"fn f(a: ref<write,N>, b: ref<read,N>) -> unit { store(a@next, read(b@next)) }\n"+G('let s = N { next: Option<ptr<N>>::None, a: usize(1) }; let t = N { next: Option<ptr<N>>::None, a: usize(1) }; loan_write(s) { |w| loan_read(t) { |r| f(w, r) } }; match s@next { None => { usize(9) }, Some(p) => { usize(9) / n }, }'),
'断つ':N+"fn f(a: ref<write,N>) -> Option<ptr<N>> { replace(a@next, Option<ptr<N>>::None) }\n"+G('let s = N { next: Option<ptr<N>>::None, a: usize(1) }; let o = loan_write(s) { |w| f(w) }; match o { None => { usize(9) / n }, Some(p) => { usize(9) }, }')}
for K in sys.argv[1:]:
  print('==',K)
  for k,s in ex.items():
    open('e.nl','w').write(s); r=subprocess.run([K,'--check','e.nl'],capture_output=True,text=True)
    print(k,r.returncode,(r.stdout+r.stderr).split('\n')[0][:150])
