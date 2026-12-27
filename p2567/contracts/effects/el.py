import itertools
from gen import run
T="sum Way { A, B(u8), C(u8) }\n"
F={
 'none':'unit',
 'brk-self':'loop (k = i) { if (k < len(s)) { let v = read(element(s, k)); store(element(s, k), v); continue(k + usize(1)); } else { break unit; } }',
 'brk-next':'loop (k = i) { if (k < len(s) && j < len(s)) { let v = read(element(s, j)); store(element(s, k), v); continue(k + usize(1)); } else { break unit; } }',
 'brk-first':'loop (k = i) { if (k < len(s) && j < len(s)) { store(element(s, k), read(element(s, j))); break unit; } else { break unit; } }',
 'brk-shift':'loop (k = i) { if (k < len(s) && k < usize(9) && { k + usize(1) } < len(s)) { let v = read(element(s, k + usize(1))); store(element(s, k), v); continue(k + usize(1)); } else { break unit; } }',
 'brk-const':'loop (k = i) { if (k < len(s)) { store(element(s, k), u8(0)); continue(k + usize(1)); } else { break unit; } }',
 'brk-swap':'loop (k = i) { if (k < len(s) && j < len(s)) { swap(element(s, k), element(s, j)); continue(k + usize(1)); } else { break unit; } }',
 'copy':'if (len(s) > usize(1)) { store(element(s, usize(0)), read(element(s, usize(1)))) } else { unit }',
 'copy-loop':'loop (i = usize(0)) { if (i >= len(s) || len(s) <= usize(1)) { return unit; } else { unit }; store(element(s, i), read(element(s, usize(1)))); continue(i + usize(1)); }',
 'copy-let':'if (len(s) > usize(1)) { let v = read(element(s, usize(1))); store(element(s, usize(0)), v) } else { unit }',
 'swap':'if (len(s) > usize(1)) { swap(element(s, usize(0)), element(s, usize(1))) } else { unit }',
 'copy-ij':'if (i < len(s) && j < len(s)) { store(element(s, i), read(element(s, j))) } else { unit }',
 'copy-ij-loop':'loop (k = usize(0)) { if (k < len(s) && j < len(s)) { let v = read(element(s, j)); store(element(s, k), v); continue(k + usize(1)); } else { return unit; } }',
}
CALL='f(ARG, usize(0), usize(1))'
mk={
 'array': 'let a = Array<u8,3>{u8(5), u8(0), u8(0)}; loan_write(a) { |r| '+CALL.replace('ARG','array_span(r)')+' }; let v = loan_read(a) { |r| read(element(array_span(r), usize(0))) }; let q = u8(100) / v; assert(q > u8(0)); unit',
 'heap': 'match try_heap_array<u8>(usize(3)) { None => { unit }, Some(h) => { let a = h; loan_write(a) { |r| let s = array_span(r); if (len(s) > usize(2)) { store(element(s, usize(0)), u8(5)); f(s, usize(0), usize(1)); let v = read(element(s, usize(0))); let q = u8(100) / v; assert(q > u8(0)); unit } else { unit } }; release_heap(a) } }',
 'struct': None}
import os
for cn,cb in mk.items():
  if not cb: continue
  for fn,b in F.items():
    src=f'fn f(s: span<write,u8>, i: usize, j: usize) -> unit {{ {b} }}\nfn main() -> unit {{ {cb} }}\n'
    r={}
    for l in('FF','11','10'): r[l]=run(src,l)
    os.environ['NL_DIFF']='1'; r['diff']=run(src,'11'); del os.environ['NL_DIFF']
    bad=r['FF'][0]!='ok' and r['diff'][0]=='ok'
    if bad: open(f'bad-{cn}-{fn}.nl','w').write(src)
    print(f'{cn:7}{fn:14}',{k:v[0] for k,v in r.items()},r['11'][1],'<<< MISS' if bad else '')
