# 出口の規則（end_operands）が除く3つの条件から漏れが通らないか。危険な形の受理は !!!。python3 exempt.py newlangc…
# 除外: 呼ぶ側が評価途中の値、loopの外側が評価途中の値、定義の検査が作る確保の模型。
import sys,subprocess
from concurrent.futures import ThreadPoolExecutor
H='''struct T { d: HeapArray<u8>, u: usize }
struct W { p: HeapArray<u8>, q: HeapArray<u8> }
fn two(b: HeapArray<u8>, k: usize) -> unit { release_heap(b); unit }
fn id(b: HeapArray<u8>) -> HeapArray<u8> { b }
fn mkt(b: HeapArray<u8>, k: usize) -> T { T { d: b, u: k } }
fn rt(t: T) -> unit { let T { d, u } = t; release_heap(d); unit }
fn relo(o: Option<HeapArray<u8>>, k: usize) -> unit { match o { None => { unit }, Some(a) => { release_heap(a); unit }, } }
'''
O='''fn rel(g: OneBacking, k: usize) -> unit { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); unit }
fn dea(a: Allocation, r: Storage, k: usize) -> unit { deallocate(a, r); unit }
'''
R='if (c) { return unit; } else { usize(1) }'
def L(x,then): return f'match try_heap_array<u8>(n) {{ None => {{ return unit; }}, Some({x}) => {{ {then} }}, }};'
def call(args,sig,body,use): # callee holds a formal; the caller hands it a fresh one, a bound one, or keeps another operand pending
    return f'fn g({sig}) -> unit {{ {body} }}\nfn f(n: usize, c: bool) -> unit {{ {use} unit }}\nfn main() -> unit {{ f(usize(3), true); f(usize(3), false); unit }}\n'
def simple(sig,body): return f'fn g({sig}) -> unit {{ {body} }}\nfn main() -> unit {{ unit }}\n'
C={}
def add(n,s,pre=H): C[n]=pre+s
S='b: HeapArray<u8>, c: bool'
U=L('a','g(a, c); unit')
for nm,b,ok in [
 ('formal',f'two(b, {R}); unit',0),('formal-ok','let k = if (c) { release_heap(b); return unit; } else { usize(1) }; two(b, k); unit',1),
 ('formal-id',f'two(id(b), {R}); unit',0),('formal-ren',f'let x = b; two(x, {R}); unit',0),
 ('formal-block',f'two({{ let x = b; x }}, {R}); unit',0),
 ('formal-if',f'two(if (c) {{ b }} else {{ id(b) }}, {R}); unit',0),
 ('formal-struct',f'let t = T {{ d: b, u: {R} }}; rt(t); unit',0),
 ('formal-some',f'relo(Option<HeapArray<u8>>::Some(b), {R}); unit',0),
 ('formal-nested',f'two(id(b), {{ two2(); {R} }}); unit',0),
 ('formal-in-loop','loop (k = usize(0)) { two(b, if (c) { break unit; } else { k }); break unit; }',0),
 ('formal-in-loop-ok','loop (k = usize(0)) { two(b, k); break unit; }',1),
 ('formal-in-loop-ret','loop (k = usize(0)) { two(b, if (c) { return unit; } else { k }); break unit; }',0),
 ('formal-cont','loop (k = usize(0)) { two(b, if (k < usize(2)) { continue(k + usize(1)); } else { k }); break unit; }',0),
 ('outer-pending','two(b, loop (k = usize(0)) { if (k < usize(2)) { continue(k + usize(1)); } else { break k; } }); unit',1),
 ('outer-pending-ret','two(b, loop (k = usize(0)) { if (c) { return unit; } else { break k; } }); unit',0),
 ('outer-pending-id-ret','two(id(b), loop (k = usize(0)) { if (c) { return unit; } else { break k; } }); unit',0),
 ('outer-pending-inner','two(b, loop (k = usize(0)) { match try_heap_array<u8>(usize(2)) { None => { break k; }, Some(z) => { two(z, if (c) { break usize(9); } else { k }); break k; }, } }); unit',0),
 ('outer-pending-inner-ok','two(b, loop (k = usize(0)) { match try_heap_array<u8>(usize(2)) { None => { break k; }, Some(z) => { two(z, k); break k; }, } }); unit',1),
 ('arm-break-result','two(loop (k = usize(0)) { break b; }, if (c) { return unit; } else { usize(1) }); unit',0),
 ('loop-result-ok','two(loop (k = usize(0)) { break b; }, usize(1)); unit',1),
 ('loop-result-pair','two(loop (k = usize(0)) { if (c) { break id(b); } else { break b; } }, usize(1)); unit',1),
 ('break-drops-second','let x = loop (k = usize(0)) { match try_heap_array<u8>(usize(2)) { None => { break b; }, Some(z) => { two(z, if (c) { break b; } else { k }); break b; }, } }; release_heap(x); unit',0),
 ('match-scrut','match Option<HeapArray<u8>>::Some(b) { None => { unit }, Some(x) => { two(x, '+R+'); unit }, }',0),
 ('two-pending',f'let w = W {{ p: b, q: match try_heap_array<u8>(usize(2)) {{ None => {{ return unit; }}, Some(z) => {{ z }}, }} }}; let W {{ p, q }} = w; release_heap(p); release_heap(q); unit',0),
 ]:
    if 'two2' in b: b=b.replace('two2(); ','')
    add(f'called/{nm}/{"ok" if ok else "bad"}',call('',S,b,U)); add(f'def/{nm}/{"ok" if ok else "bad"}',simple(S,b))
# the caller keeps its own operand pending while the callee leaves early
add('caller-pending/ok',f'fn e(c: bool) -> usize {{ if (c) {{ return usize(1); }} else {{ unit }}; usize(2) }}\nfn f(n: usize, c: bool) -> unit {{ {L("a","two(a, e(c)); unit")} unit }}\nfn main() -> unit {{ f(usize(3), true); f(usize(3), false); unit }}\n')
add('caller-pending-callee-leaks/bad',f'fn e(b: HeapArray<u8>, c: bool) -> usize {{ two(b, if (c) {{ return usize(1); }} else {{ usize(0) }}); usize(2) }}\nfn f(n: usize, c: bool) -> unit {{ {L("a", L("z","two(a, e(z, c)); unit").replace("return unit;","release_heap(a); return unit;")+" unit")} unit }}\nfn main() -> unit {{ f(usize(3), true); f(usize(3), false); unit }}\n')
# heap parts: the model of a formal allocation
P='let OneBacking { allocation, raw } = g;'
Q='match try_allocate_one<u8>() { None => { unit }, Some(o) => { g(o, c); unit }, };'
for nm,b,ok in [
 ('g',f'rel(g, {R}); unit',0),('g-ok','let k = if (c) { rel(g, usize(0)); return unit; } else { usize(1) }; rel(g, k); unit',1),
 ('parts',f'{P} dea(allocation, raw, {R}); unit',0),('parts-ok',f'{P} dea(allocation, raw, usize(1)); unit',1),
 ('parts-raw-only',f'{P} dea(allocation, if (c) {{ return unit; }} else {{ raw }}, usize(1)); unit',0),
 ('rebuilt',f'{P} rel(OneBacking {{ allocation: allocation, raw: raw }}, {R}); unit',0),
 ('loop-break',f'loop (k = usize(0)) {{ rel(g, if (c) {{ break unit; }} else {{ k }}); break unit; }}',0),
 ('outer-loop',f'rel(g, loop (k = usize(0)) {{ if (c) {{ return unit; }} else {{ break k; }} }}); unit',0),
 ('outer-loop-ok',f'rel(g, loop (k = usize(0)) {{ if (c) {{ break usize(0); }} else {{ break k; }} }}); unit',1)]:
    s='g: OneBacking, c: bool'; w='ok' if ok else 'bad'
    h=O if 'dea' in b else O.split('fn dea')[0]; add(f'called/{nm}/{w}',call('',s,b,Q),h); add(f'def/{nm}/{w}',simple(s,b),h)
if __name__=='__main__':
    def run(a):
        k,s=a; q=subprocess.run([k,'--check','/dev/stdin'],input=s.encode(),capture_output=True); t=(q.stdout+q.stderr).decode(); return 'OK' if q.returncode==0 else t[t.find('['):t.find(']')+1]
    with ThreadPoolExecutor(4) as ex:
        for n,s in C.items():
            r=list(ex.map(run,[(k,s) for k in sys.argv[1:]])); print('!!!' if n.endswith('bad') and 'OK' in r else ' x ' if n.endswith('ok') and set(r)!={'OK'} else '   ',n,*r)
