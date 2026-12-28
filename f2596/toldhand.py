"""要約で決める呼出し（段C、PR 2606）の手書きの組。python3 toldhand.py newlangc
悪は必ず断る。良は対照で、mainで通る物。乱数と effects.py が届かない所：最後の要素、範囲の一部、持ち主の中、終わらない関数、早い戻りだけの関数、来ない腕、2段の呼出し"""
import sys,subprocess,tempfile
from concurrent.futures import ThreadPoolExecutor
D='''struct P { i: usize, j: usize }
struct T { data: HeapArray<usize>, used: usize }
sum V { A(usize), B, }
fn all(d: span<write,usize>, n: usize) -> unit { loop (i = usize(0)) { if (i < len(d)) { store(element(d, i), n); continue(i + usize(1)); } else { break unit; } } }
fn at(d: span<write,usize>, i: usize, n: usize) -> unit { if (i < len(d)) { store(element(d, i), n) } else { unit } }
fn two(d: span<write,usize>, n: usize) -> unit { all(d, n) }
fn spin(a: ref<write,usize>) -> usize { loop (i = usize(0)) { store(a, usize(9)); continue(i); } }
fn only(c: bool, n: usize) -> usize { if (c) { return n; } else { return usize(3); } }
fn low(n: usize) -> usize { if (n < usize(4)) { return n; } else { unit }; if (n < usize(2)) { return usize(99); } else { unit }; usize(4) }
fn mark(t: ref<write,T>, n: usize) -> unit { store(t@used, n) }
fn inside(t: ref<write,T>, i: usize, n: usize) -> unit { let s = array_span(t@data); if (i < len(s)) { store(element(s, i), n) } else { unit } }
fn renew(t: ref<write,T>) -> unit { match try_heap_array<usize>(usize(1)) { None => { unit }, Some(h) => { release_heap(replace(t@data, h)) }, } }
fn sum1(v: V) -> usize { match v { A(x) => { if (x < usize(5)) { x } else { usize(5) } }, B => { usize(50) }, } }
fn both(a: ref<write,usize>, b: ref<write,usize>) -> unit { store(a, usize(1)); store(b, usize(100)) }
fn same(a: ref<write,usize>, n: usize) -> usize { store(a, n); n }
fn rd(a: ref<read,usize>) -> usize { read(a) }
fn cut(s: span<read,u8>, n: usize) -> usize { if (n <= len(s)) { n } else { len(s) } }
'''
def arr(i,call,size=3):
    return f'fn tried(g: ref<write,Array<usize,{size}>>, s: span<read,u8>, n: usize) -> u8 {{ let o = array_span(g); let k = read(element(o, usize({i}))); if (k < len(s)) {{ {call}; read(element(s, read(element(o, usize({i}))))) }} else {{ u8(0) }} }}'
def own(call,use): return f'fn tried(t: ref<write,T>, s: span<read,u8>, n: usize) -> u8 {{ {use[0]} if (k < len(s)) {{ {call}; {use[1]} }} else {{ u8(0) }} }}'
def loc(i,call):
    return f'fn tried(s: span<read,u8>, n: usize) -> usize {{ let g = Array<usize,3>{{usize(1),usize(1),usize(1)}}; loan_write(g) {{ |w| let o = array_span(w); {call}; let q = array_span(w); usize(1) - read(element(q, usize({i}))) }} }}'
U=('let k = read(t@used);','read(element(s, read(t@used)))')
C=[]
for i in(0,1,2):
    C+=[(1,f'全部の要素を書く {i}',arr(i,'all(o, n)')),(1,f'2段で全部の要素を書く {i}',arr(i,'two(o, n)')),(1,f'どこかの要素を書く {i}',arr(i,'at(o, n, n)')),(1,f'{i}番を書く',arr(i,f'at(o, usize({i}), n)')),(0,f'書かない {i}',arr(i,'let z = cut(s, n)'))]
    for a in(0,1,2):
        for l in range(1,4-a): C.append((1 if a<=i<a+l else 0,f'一部[{a},+{l})を書く {i}',arr(i,f'let u = subspan(o, usize({a}), usize({l})); all(u, n)')))
for i in(0,1,2):
    C+=[(1,f'局所の配列の全部を書く {i}',loc(i,'all(o, n)')),(1,f'局所の配列のどこかを書く {i}',loc(i,'at(o, n, n)')),(0,f'局所の配列に書かない {i}',loc(i,'let z = cut(s, n)'))]
    for a in(0,1,2):
        for l in range(1,4-a): C.append((1 if a<=i<a+l else 0,f'局所の配列の一部[{a},+{l})を書く {i}',loc(i,f'let u = subspan(o, usize({a}), usize({l})); all(u, n)')))
C+=[(1,'持ち主の欄を書く',own('mark(t, n)',U)),(0,'持ち主の中の要素だけを書く',own('inside(t, n, n)',U)),(1,'持ち主の配列を入れ替えて前の範囲を使う','fn tried(t: ref<write,T>) -> usize { let s = array_span(t@data); if (usize(3) < len(s)) { renew(t); read(element(s, usize(3))) } else { usize(0) } }'),
(1,'入れ替えた後に前の長さを使う','fn tried(t: ref<write,T>) -> usize { let n = len(array_span(t@data)); renew(t); let s = array_span(t@data); if (usize(3) < n) { read(element(s, usize(3))) } else { usize(0) } }'),
(1,'持ち主の中の要素の値を信じる','fn tried(t: ref<write,T>, s: span<read,u8>, n: usize) -> u8 { let o = array_span(t@data); if (usize(1) < len(o)) { let k = read(element(o, usize(1))); if (k < len(s)) { inside(t, n, n); let q = array_span(t@data); if (usize(1) < len(q)) { read(element(s, read(element(q, usize(1))))) } else { u8(0) } } else { u8(0) } } else { u8(0) } }'),
(1,'早い戻りだけ','fn tried(c: bool, n: usize) -> usize { only(c, n) + usize(1) }'),(0,'早い戻りだけの対照','fn tried(c: bool, n: usize) -> usize { if (n < usize(9)) { only(c, n) + usize(1) } else { usize(0) } }'),
(0,'来ない早い戻り','fn tried(n: usize) -> usize { usize(4) - low(n) }'),(1,'来ない早い戻りと悪い差','fn tried(n: usize) -> usize { usize(3) - low(n) }'),
(1,'直和の答え','fn tried(v: V) -> usize { usize(5) - sum1(v) }'),(0,'直和の答えの対照','fn tried(v: V) -> usize { usize(50) - sum1(v) }'),
(1,'2つに書く、1つ目','fn tried(a: ref<write,usize>, b: ref<write,usize>) -> usize { both(a, b); usize(0) + read(a) - usize(2) }'),(1,'2つに書く、2つ目','fn tried(a: ref<write,usize>, b: ref<write,usize>, s: span<read,u8>) -> u8 { if (read(b) < len(s)) { both(a, b); read(element(s, read(b))) } else { u8(0) } }'),
(0,'同じ場所を2つ渡しても安全な本体','fn tried(a: ref<write,usize>) -> unit { both(a, a) }'),(0,'同じ欄を2つ渡しても安全な本体','fn tried(p: ref<write,P>) -> unit { both(p@i, p@i) }'),(0,'structの2つの欄','fn tried(p: ref<write,P>) -> unit { both(p@i, p@j) }'),
(1,'書いた値の後の比べ','fn tried(a: ref<write,usize>, s: span<read,u8>, n: usize) -> u8 { let k = same(a, n); if (rd(a) < len(s)) { same(a, len(s)); read(element(s, rd(a))) } else { u8(0) } }'),
(1,'終わらない関数の後の書いた値','fn tried(a: ref<write,usize>, s: span<read,u8>, c: bool) -> u8 { if (read(a) < len(s)) { if (c) { same(a, usize(9)); unit } else { unit }; read(element(s, read(a))) } else { u8(0) } }'),
(0,'長さで切る','fn tried(s: span<read,u8>, n: usize) -> u8 { let k = cut(s, n); if (k < len(s)) { read(element(s, k)) } else { u8(0) } }'),(1,'長さで切って端','fn tried(s: span<read,u8>, n: usize) -> u8 { let k = cut(s, n); read(element(s, k)) }')]
def one(c):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as h:
        h.write(D+c[2]+'\nfn main() -> unit { unit }\n'); h.flush(); q=subprocess.run([sys.argv[1],'--check',h.name],capture_output=True,text=True); return q.returncode==0,q.stderr
w=o=0
with ThreadPoolExecutor(4) as ex:
    for (b,n,t),(a,e) in zip(C,ex.map(one,C)):
        if b and a: w+=1; print('!!!',n)
        if not b and not a: o+=1; print('対照が断られた',n,e[:200].split('error')[-1])
        if b and '-v' in sys.argv: print(n,e[:200].split('error')[-1].strip())
print(len(C),'本 誤受理',w,'対照が断られた',o)
