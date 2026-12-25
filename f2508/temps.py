# 評価の途中の持ち主と、合流する腕の持ち主。危険な形が受理されたら !!! を出す。python3 temps.py newlangc
import subprocess,sys
from heap import P,G,FA,FB,A,AB
T=P+'''enum_
fn two(b: HeapArray<u8>, k: usize) -> unit { release_heap(b); unit }
fn mk(b: HeapArray<u8>, k: usize) -> Text { Text { data: b, used: k } }
fn id(b: HeapArray<u8>) -> HeapArray<u8> { b }
fn pairup(p: HeapArray<u8>, q: HeapArray<u8>) -> Two { Two { p: p, q: q } }
fn opt(n: usize) -> Option<HeapArray<u8>> { try_heap_array<u8>(n) }
fn gone(b: HeapArray<u8>) -> usize { release_heap(b); usize(0) }
'''.replace('enum_\n','')
E={'return':'return unit;','fine':None}
X='if (c) { return unit; } else { usize(1) }'
Y='if (c) { release_heap(b); return unit; } else { usize(1) }'
C={
# an owner is already evaluated when a later operand leaves
'arg-return/bad':A+f' two(a, {X});',
'field-return/bad':A+f' let t = Text {{ data: a, used: {X} }}; drop(t);',
'ctor-return/bad':A+f' let t = mk(a, {X}); drop(t);',
'arg-return-2/bad':AB+' let t = pairup(a, if (c) { release_heap(b); return unit; } else { b }); let Two { p, q } = t; release_heap(p); release_heap(q);',
'field-return-2/bad':AB+' let t = Two { p: a, q: if (c) { release_heap(b); return unit; } else { b } }; let Two { p, q } = t; release_heap(p); release_heap(q);',
'arg-return-first/ok':A+' let k = if (c) { release_heap(a); return unit; } else { usize(1) }; two(a, k);',
'loop-arg-break/bad':' loop (k = usize(0)) {'+A.replace('return unit;','break unit;')+' two(a, if (c) { break unit; } else { k }); if (k < i) { continue(k + usize(1)); } else { break unit; } };',
'loop-arg-continue/bad':' loop (k = usize(0)) { if (k < i) { unit } else { break unit; };'+A.replace('return unit;','break unit;')+' two(a, if (c) { continue(k + usize(1)); } else { k }); continue(k + usize(1)); };',
'loop-arg/ok':' loop (k = usize(0)) { if (k < i) { unit } else { break unit; };'+A.replace('return unit;','break unit;')+' two(a, k); continue(k + usize(1)); };',
'match-arg-return/bad':A+' two(a, match opt(m) { None => { return unit; }, Some(k) => { gone(k) }, });',
'try-arg/bad':A+' let t = Two { p: a, q: match opt(m) { None => { return unit; }, Some(k) => { k }, } }; let Two { p, q } = t; release_heap(p); release_heap(q);',
'id-return/bad':A+' release_heap(if (c) { return unit; } else { a });',
# arms
'arm-keeps/bad':AB+' let x = if (c) { a } else { b }; release_heap(x);',
'arm-both/ok':AB+' let x = if (c) { release_heap(b); a } else { release_heap(a); b }; release_heap(x);',
'arm-both/bad':AB+' let x = if (c) { release_heap(b); a } else { release_heap(b); a }; release_heap(x); release_heap(a);',
'arm-new/bad':A+' let x = if (c) { a } else { match opt(m) { None => { a }, Some(k) => { k }, } }; release_heap(x);',
'arm-new/ok':A+' let x = if (c) { a } else { match opt(m) { None => { a }, Some(k) => { release_heap(a); k }, } }; release_heap(x);',
'drop-value/bad':A+' id(a);',
'drop-arm/bad':A+' if (c) { id(a); unit } else { release_heap(a) };',
'drop-opt/bad':' opt(n);',
'drop-opt-arm/bad':' let k = if (c) { opt(n); usize(1) } else { usize(0) };',
'ignore-payload/bad':' match opt(n) { None => { unit }, Some(_) => { unit }, };',
'loan-result/bad':A+' loan_read(a) { |r| opt(m) };'+FA,
'shadow-consume/bad':A+' let x = Text { data: a, used: n }; let Text { data, used } = x; release_heap(data); drop(x);',
'loop-new/bad':' loop (k = usize(0)) {'+A.replace('return unit;','break unit;')+' if (k < i) { continue(k + usize(1)); } else { release_heap(a); break unit; } };',
'loop-breaks/bad':A+' loop (k = usize(0)) { if (c) { release_heap(a); break unit; } else { unit }; if (k < i) { continue(k + usize(1)); } else { break unit; } };',
'loop-breaks-2/bad':A+' let x = loop (k = usize(0)) { if (c) { break a; } else { unit }; if (k < i) { continue(k + usize(1)); } else { release_heap(a); match opt(m) { None => { return unit; }, Some(z) => { break z; }, } } }; release_heap(x); release_heap(a);',
'loop-breaks/ok':A+' let x = loop (k = usize(0)) { if (c) { break a; } else { unit }; if (k < i) { continue(k + usize(1)); } else { release_heap(a); match opt(m) { None => { return unit; }, Some(z) => { break z; }, } } }; release_heap(x);',
# lengths after a choice
'join-len/bad':AB+' let x = if (c) { release_heap(b); a } else { release_heap(a); b }; loan_read(x) { |r| if (i < n) { see(read(element(array_span(r), i))) } else { unit } }; release_heap(x);',
'join-opt-len/bad':' let o = if (c) { try_heap_array<u8>(n) } else { try_heap_array<u8>(m) }; match o { None => { unit }, Some(x) => { loan_read(x) { |r| if (i < n) { see(read(element(array_span(r), i))) } else { unit } }; release_heap(x) }, };',
'join-loop-len/bad':A+' let x = loop (k = usize(0)) { if (c) { break a; } else { unit }; if (k < i) { continue(k + usize(1)); } else { release_heap(a); match opt(m) { None => { return unit; }, Some(z) => { break z; }, } } }; loan_read(x) { |r| if (i < n) { see(read(element(array_span(r), i))) } else { unit } }; release_heap(x);',
'loop-each-len/bad':' loop (k = usize(0)) { let a = match try_heap_array<u8>(k) { None => { break unit; }, Some(z) => { z }, }; loan_read(a) { |r| if (k < n) { see(read(element(array_span(r), k))) } else { unit } }; release_heap(a); if (k < i) { continue(k + usize(1)); } else { break unit; } };',
'keep-len-write/ok':A+' let x = Text { data: a, used: n }; if (c) { loan_write(x) { |r| store(r@used, usize(0)) } } else { unit }; loan_read(x) { |r| if (i < n) { see(read(element(array_span(r@data), i))) } else { unit } }; drop(x);',
'used-is-not-len/bad':A+' let x = Text { data: a, used: n }; if (c) { loan_write(x) { |r| store(r@used, i) } } else { unit }; let u = x@used; loan_read(x) { |r| if (i < u) { see(read(element(array_span(r@data), i))) } else { unit } }; drop(x);',
}
def full(b): return T+f'fn f(n: usize, m: usize, i: usize, c: bool) -> unit {{\n{b}\n unit\n}}\nfn main() -> unit {{ f(usize(3), usize(1), usize(2), true); f(usize(3), usize(1), usize(2), false); f(usize(0), usize(0), usize(0), false) }}\n'
if __name__=='__main__':
    for n,b in C.items():
        q=subprocess.run([sys.argv[1],'--check','/dev/stdin'],input=full(b).encode(),capture_output=True,timeout=60); t=(q.stdout+q.stderr).decode(errors='replace')
        r='OK' if q.returncode==0 else t[t.find('['):t.find(']')+1] or t[:80]
        print('!!!' if n.endswith('bad') and r=='OK' or 'internal' in t else '   ',n,r)
