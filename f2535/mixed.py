# 第14回（#2535）：HeapArray と、元の Allocation・Storage を一緒に持つ積を、持ち主を運ぶ Option・直和に入れる形。
# §26.26a の「HeapArray を field に持つ完成した積」に文の上では入るが、Allocation と Storage の組は腕ごとに保つ別の検査（§§18.1d–e）が要る。
# bad は、別の領域の組で解放する。ok を断るのは構わない（範囲外）。python3 mixed.py newlangc…
import sys
from owner import chk
D='''struct G { data: HeapArray<u8>, allocation: Allocation, raw: Storage }
struct N { allocation: Allocation, raw: Storage }
sum M { One(G), Two(G), Nil }
fn endg(g: G) -> unit { let G { data, allocation, raw } = g; release_heap(data); deallocate(allocation, raw) }
'''
def body(x,y,mk,use): return f'''fn f(c: bool) -> unit {{
 match try_heap_array<u8>(usize(1)) {{ None => {{ unit }}, Some(h1) => {{
 match try_heap_array<u8>(usize(1)) {{ None => {{ release_heap(h1); unit }}, Some(h2) => {{
 match try_allocate_one<u8>() {{ None => {{ release_heap(h1); release_heap(h2); unit }}, Some(p) => {{
 let OneBacking {{ allocation: a1, raw: r1 }} = p;
 match try_allocate_one<u8>() {{ None => {{ release_heap(h1); release_heap(h2); deallocate(a1, r1); unit }}, Some(q) => {{
 let OneBacking {{ allocation: a2, raw: r2 }} = q;
 let x = G {{ data: h1, allocation: a1, raw: {x} }}; let y = G {{ data: h2, allocation: a2, raw: {y} }};
 {mk} {use}
 unit }}, }} }}, }} }}, }} }}, }} }}
fn main() -> unit {{ unit }}
'''
EO='match s { None => { unit }, Some(g) => { endg(g) }, };'; EM='match s { One(g) => { endg(g) }, Two(g) => { endg(g) }, Nil => { unit }, };'
SPLIT='match s { One(g) => { let G { data, allocation, raw } = g; release_heap(data); let G { data: d2, allocation: b2, raw: w2 } = t; release_heap(d2); %s }, Two(g) => { endg(g); endg(t) }, Nil => { endg(t) }, };'
C={
'plain/ok':('r1','r2','','endg(x); endg(y);'),'plain/bad':('r2','r1','','endg(x); endg(y);'),
'option/ok':('r1','r2','let s = Option<G>::Some(x);',EO+' endg(y);'),'option/bad':('r2','r1','let s = Option<G>::Some(x);',EO+' endg(y);'),
'sum/ok':('r1','r2','let s = M::One(x);',EM+' endg(y);'),'sum/bad':('r2','r1','let s = M::One(x);',EM+' endg(y);'),
'join/ok':('r1','r2','let s = if (c) { endg(y); M::One(x) } else { endg(x); M::Two(y) };',EM),
'join/bad':('r2','r1','let s = if (c) { M::One(x) } else { M::Two(x) };',EM+' endg(y);'),
'split/ok':('r1','r2','let s = M::One(x); let t = y;',SPLIT%'deallocate(allocation, raw); deallocate(b2, w2)'),
'split/bad':('r1','r2','let s = M::One(x); let t = y;',SPLIT%'deallocate(allocation, w2); deallocate(b2, raw)'),
'join-split/bad':('r1','r2','let z = if (c) { M::One(x) } else { M::Two(x) }; let s = z; let t = y;',SPLIT.replace('Two(g) => { endg(g); endg(t) }','Two(g) => { let G { data, allocation, raw } = g; release_heap(data); let G { data: d3, allocation: b3, raw: w3 } = t; release_heap(d3); deallocate(allocation, w3); deallocate(b3, raw) }')%'deallocate(allocation, raw); deallocate(b2, w2)'),
}
for k in sys.argv[1:]:
    for n,a in C.items():
        r=chk(k,(D if 'plain' not in n else ''.join(l+'\n' for l in D.split('\n') if not l.startswith('sum')))+body(*a)); print('!!!' if n.endswith('bad') and r in('OK','CRASH') else '   ',n,r)
