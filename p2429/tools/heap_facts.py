S='struct Node { p: u8, q: usize }\n'
def prog(body,after='',init='usize(0)',pre=''):
    return S+f'fn f(n: usize) -> usize {{ {pre} let t0 = usize(0); let z = match try_allocate_one<Node>() {{ None => {{ usize(0) }}, Some(g) => {{ let OneBacking {{ allocation, raw }} = g; let a = allocation; let v = into_slot<Node>(raw); let d = lifetime_domain(); let p = loan_read(d) {{ |s| initialize(v, Node {{ p: u8(1), q: {init} }}, s) }}; loop (i = usize(0)) {{ if (i < n) {{ {body} continue(i + usize(1)); }} else {{ break unit; }} }}; {after} let e = loan_exclusive_read(d) {{ |z| destroy(p, z) }}; let f = erase_slot<Node>(e); deallocate(a, f); finalize_domain(d); usize(0) }}, }}; z }}\nfn main() -> unit {{ let r = f(usize(2)); unit }}\n'
rd='let k = loan_read(d) { |s| let r = ref_from_ptr(read, p, s); read(r@q) };'
wr=lambda v:f'loan_read(d) {{ |s| let r = ref_from_ptr(write, p, s); store(r@q, {v}) }};'
A='let arr = Array<u8, 3>{u8(1), u8(2), u8(3)};'
ix='let y = loan_read(arr) { |h| read(element(array_span(h), k)) };'
AL='match try_allocate_one<u8>() { None => { unit }, Some(h) => { let OneBacking { allocation, raw } = h; %s deallocate(allocation, raw); unit }, };'
out={}
out['nowrite']=prog(rd+ix,pre=A)                      # ok to accept
out['BADidx']=prog(rd+ix+wr('usize(5)'),pre=A)
out['BADidx2']=prog(rd+ix+wr('i + usize(3)'),pre=A)
out['BADafter']=prog(wr('usize(5)'),rd+ix,pre=A)
out['BADafter2']=prog(AL%wr('usize(5)'),rd+ix,pre=A)
out['BADalloc']=prog(rd+ix+AL%wr('usize(5)'),pre=A)
out['BADalloc2']=prog(AL%(rd+ix+wr('usize(5)')),pre=A)
out['BADdiv']=prog(rd+'let y = usize(6) / k;'+AL%wr('usize(0)'),init='usize(1)')
out['BADadd']=prog(rd+'let y = k + usize(1);'+wr('usize(18446744073709551615)'))
out['BADbreak']=prog(AL%(wr('usize(5)')+'deallocate(allocation, raw); break unit;') if 0 else 'match try_allocate_one<u8>() { None => { unit }, Some(h) => { let OneBacking { allocation, raw } = h; '+wr('usize(5)')+' deallocate(allocation, raw); break unit; }, };',rd+ix,pre=A)
out['okguard']=prog(rd+'if (k < usize(3)) { '+ix+' unit } else { unit };'+AL%wr('usize(5)'),pre=A)
out['okidx']=prog(rd+ix+AL%wr('usize(2)'),pre=A)
for k,t in out.items(): open(k+'.nl','w').write(t)
