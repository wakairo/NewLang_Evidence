"""1つの積に HeapArray が2つある形の入替え（#2688）。usage: twoheap35.py newlangc"""
import sys; K=sys.argv[1]; sys.argv=['x']
import run
D='struct Two { x: HeapArray<u8>, y: HeapArray<u8>, used: usize }\n'
M='fn main() -> unit { unit }\n'
def t(lx,ly,body): return D+f'export(c) fn go(c: bool, d: bool) -> u8 {{ match try_heap_array<u8>(usize({lx})) {{ None => {{ u8(0) }}, Some(h1) => {{ match try_heap_array<u8>(usize({ly})) {{ None => {{ release_heap(h1); u8(0) }}, Some(h2) => {{ let a = Two {{ x: h1, y: h2, used: usize(0) }}; {body} }}, }} }}, }} }}\n'+M
AT=lambda k,f,i:f'loan_read({k}) {{ |s| read(element(array_span(s@{f}), usize({i}))) }}'
END='let Two { x: k1, y: k2, used: k3 } = k; release_heap(k1); release_heap(k2); v'
SWAP='let Two { x: a1, y: a2, used: a3 } = a; let k = Two { x: a2, y: a1, used: a3 }; '
COND='let Two { x: a1, y: a2, used: a3 } = a; let k = if (c) { Two { x: a2, y: a1, used: a3 } } else { Two { x: a1, y: a2, used: a3 } }; '
# くり返しの中で2つの欄を入れ替える（今のmainで書ける形：空の配列を仮に置く）
LOOP='let b = a; let n = loan_write(b) { |w| loop (i = u8(0)) { if (i < u8(%s)) { match try_heap_array<u8>(usize(0)) { None => { break i; }, Some(z) => { let p = replace(w@x, z); let q = replace(w@y, p); release_heap(replace(w@x, q)); continue(i + u8(1)); }, } } else { break i; } } }; let k = b; '
L=[]
for nm,pre in('入替え',SWAP),('条件つき',COND),('くり返し0回か1回',LOOP%1),('くり返し3回',LOOP%3):
  for lx,ly in((4,4),(4,1),(1,4)):
    for f in'xy': L.append((nm,lx,ly,f,t(lx,ly,pre+f'let v = {AT("k",f,3)}; '+END)))
L.append(('周の中の2周目',4,1,'x',t(4,1,'let b = a; let n = loan_write(b) { |w| loop (i = u8(0)) { if (i < u8(2)) { let e = read(element(array_span(w@x), usize(3))); match try_heap_array<u8>(usize(0)) { None => { break i; }, Some(z) => { let p = replace(w@x, z); let q = replace(w@y, p); release_heap(replace(w@x, q)); continue(i + u8(1)); }, } } else { break i; } } }; let k = b; let v = u8(1); '+END)))
L.append(('同じ配列を2つの欄へ',4,4,'x',t(4,4,'let Two { x: a1, y: a2, used: a3 } = a; release_heap(a2); let k = Two { x: a1, y: a1, used: a3 }; let v = u8(1); '+END)))
for r in L: print(*r[:4],run.run(K,r[4]))
