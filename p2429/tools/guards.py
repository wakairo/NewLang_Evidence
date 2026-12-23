AL='match try_allocate_one<u8>() { None => { %s }, Some(h) => { let OneBacking { allocation, raw } = h; %s deallocate(allocation, raw); %s }, };'
A='let arr = Array<u8, 3>{u8(1), u8(2), u8(3)}; let c = n;'
def ix(k): return f'let y = loan_read(arr) {{ |h| read(element(array_span(h), {k})) }};'
rc='let k = loan_read(c) { |r| read(r) };'
def w(v): return f'loan_write(c) {{ |r| store(r, {v}) }};'
def P(b): return f'fn f(n: usize, m: usize) -> usize {{ {A} {b} usize(0) }}\nfn main() -> unit {{ let r = f(usize(2), usize(9)); unit }}\n'
o={}
o['ok1']=P('if (n < usize(3)) { '+AL%('unit',ix('n'),'unit')+' unit } else { unit };')
o['ok2']=P('if (c < usize(3)) { '+AL%('unit',rc+ix('k'),'unit')+' unit } else { unit };')
o['BAD1']=P('if (c < usize(3)) { '+AL%('unit',w('m')+rc+ix('k'),'unit')+' unit } else { unit };')
o['BAD2']=P('if (c < usize(3)) { '+AL%('unit',w('m'),'unit')+rc+ix('k')+' unit } else { unit };')
o['BAD3']=P('if (c < usize(3)) { '+AL%(w('m')+'unit','','unit')+rc+ix('k')+' unit } else { unit };')
o['BAD4']=P('if (c < usize(3)) { loop (i = usize(0)) { if (i < m) { '+AL%('unit',rc+ix('k')+w('m'),'unit')+' continue(i + usize(1)); } else { break unit; } }; unit } else { unit };')
o['ok5']=P('if (n < usize(3)) { loop (i = usize(0)) { if (i < m) { '+AL%('unit',ix('n'),'unit')+' continue(i + usize(1)); } else { break unit; } }; unit } else { unit };')
o['BAD6']=P(AL%('unit','if (c < usize(3)) { '+w('m')+rc+ix('k')+' unit } else { unit };','unit'))
o['BAD7']=P(AL%('unit','if (n < usize(3)) { unit } else { unit };'+ix('n'),'unit'))
o['BAD8']=P(AL%('unit','if (n < usize(3)) { unit } else { unit };','unit')+ix('n'))
o['ok8']=P(AL%('unit','if (n < usize(3)) { unit } else { deallocate(allocation, raw); return usize(1); };','unit'))
o['ok9']=P(AL%('return usize(1);','if (n < usize(3)) { unit } else { deallocate(allocation, raw); return usize(1); };','unit')+ix('n'))
o['BAD9']=P(AL%('unit','if (n < usize(3)) { unit } else { deallocate(allocation, raw); return usize(1); };','unit')+ix('n'))
o['BAD10']=P('if (n < usize(3)) { unit } else { '+AL%('unit',ix('n'),'unit')+' unit };')
o['BAD11']=P('let i = m; if (i < usize(3)) { '+AL%('unit',ix('n'),'unit')+' unit } else { unit };')
o['BAD12']=P('loop (i = usize(0)) { if (i < usize(3)) { '+AL%('unit',ix('i'),'unit')+' continue(i + usize(1)); } else { '+ix('i')+' break unit; } };')
o['ok12']=P('loop (i = usize(0)) { if (i < usize(3)) { '+AL%('unit',ix('i'),'unit')+' continue(i + usize(1)); } else { break unit; } };')
o['ok13']=P('if (m == usize(0)) { unit } else { '+AL%('unit','let z = n / m;','unit')+' unit };')
o['BAD13']=P('if (m == usize(0)) { '+AL%('unit','let z = n / m;','unit')+' unit } else { unit };')
for k,t in o.items(): open(k+'.nl','w').write(t)
for q in ('ok2x',P('if (c < usize(3)) { '+rc+ix('k')+' unit } else { unit };')),('ok9x',P('if (n < usize(3)) { unit } else { return usize(1); };'+ix('n'))),('ok9y',P(AL%('unit','unit;','unit')+'if (n < usize(3)) { unit } else { return usize(1); };'+ix('n'))),('ok9z',P('if (n < usize(3)) { unit } else { return usize(1); };'+AL%('unit',ix('n'),'unit')+ix('n'))):
    open(q[0]+'.nl','w').write(q[1])
