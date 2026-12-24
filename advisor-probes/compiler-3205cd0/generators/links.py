def w(n,s): open(n+'.nl','w').write(s+'\n')
L='s: ref<read,LifetimeDomain>'
# --- fwd fixed
for t,decl,ty,init,rd,rt,val in [('u8','','u8','u8(4)','read(r)','u8','u8(4)'),('plain','struct T { a: u16, b: u8 }\n','T','T { a: u16(4), b: u8(1) }','read(r@a)','u16','u16(4)'),('node','struct T { a: u16, next: Option<ptr<T>> }\n','T','T { a: u16(4), next: Option<ptr<T>>::None }','read(r@a)','u16','u16(4)')]:
    pre=f'''fn main() -> unit {{ match try_allocate_one<{ty}>() {{ None => {{ unit }}, Some(gr) => {{
 let OneBacking {{ allocation, raw }} = gr; let own = allocation; let s0 = into_slot<{ty}>(raw); let d = lifetime_domain();
 let p = loan_read(d) {{ |z| initialize(s0, {init}, z) }};
'''
    end=f' let e = loan_exclusive_read(d) {{ |z| destroy(p, z) }}; let k = erase_slot<{ty}>(e); deallocate(own, k); finalize_domain(d); unit }}, }} }}'
    f=f'fn f(p: ptr<{ty}>, {L}) -> {rt} {{ let r = ref_from_ptr(read, p, s); {rd} }}\nfn g(p: ptr<{ty}>, {L}) -> {rt} {{ f(p, s) }}\nfn h({L}, p: ptr<{ty}>) -> {rt} {{ g(p, s) }}\n'
    w(f'fwd_{t}_ok',decl+f+pre+f' let q = loan_read(d) {{ |z| h(z, p) }}; assert(q == {val});'+end)
    w(f'fwduaf_{t}_BAD',decl+f+pre+f' let e = loan_exclusive_read(d) {{ |z| destroy(p, z) }}; let q = loan_read(d) {{ |z| h(z, p) }}; let k = erase_slot<{ty}>(e); deallocate(own, k); finalize_domain(d); unit }}, }} }}')
    # domain-owning loan inside helper
    w(f'loanin_{t}_ok',decl+f'fn f(p: ptr<{ty}>, dd: ref<read,LifetimeDomain>) -> bool {{ let r = ref_from_ptr(read, p, dd); let v = {rd}; if (v == {val}) {{ return true; }} else {{ return false; }} }}\n'+pre+' let q = loan_read(d) { |z| f(p, z) }; assert(q);'+end)
    w(f'member_{t}_ok',decl+f'struct H {{ h: ptr<{ty}>, n: u8 }}\n'+pre+f' let hh = H {{ h: p, n: u8(1) }}; let q = loan_read(d) {{ |z| let r = ref_from_ptr(read, hh.h, z); {rd} }}; assert(q == {val});'+end)
    # alloc in a function, returning a value
    w(f'allocfn_{t}_ok',decl+f'fn once(v: u8) -> u8 {{\n    let d = lifetime_domain();\n    let out = match try_allocate_one<{ty}>() {{ None => {{ u8(0) }}, Some(gr) => {{ let OneBacking {{ allocation, raw }} = gr; let own = allocation; let s0 = into_slot<{ty}>(raw); let p = loan_read(d) {{ |z| initialize(s0, {init}, z) }}; let e = loan_exclusive_read(d) {{ |z| destroy(p, z) }}; let k = erase_slot<{ty}>(e); deallocate(own, k); v }}, }};\n    finalize_domain(d); out }}\nfn main() -> unit {{ let r = once(u8(3)); assert(r <= u8(3)); unit }}')
    # init in helper returning ptr
    w(f'mkroot_{t}_ok',decl+f'fn mk(e: Slot<{ty}>, {L}) -> ptr<{ty}> {{ initialize(e, {init}, s) }}\n'+pre.replace(f'initialize(s0, {init}, z)','mk(s0, z)')+end)
# --- two nodes
N='struct N { v: u16, next: Option<ptr<N>>, prev: Option<ptr<N>> }\n'
def two(fns,body,dom2=False,qd='d',endq=None,endp=None,after=''):
    I='N { v: u16(%d), next: Option<ptr<N>>::None, prev: Option<ptr<N>>::None }'
    endq=endq if endq is not None else f'let eq = loan_exclusive_read({qd}) {{ |z| destroy(q, z) }}; deallocate(aq, erase_slot<N>(eq));'
    dd=' let d2 = lifetime_domain();' if dom2 else ''
    fd=' finalize_domain(d2);' if dom2 else ''
    return N+fns+f'''
fn pickc() -> bool {{ match try_allocate_one<u8>() {{ None => {{ false }}, Some(c0) => {{ let OneBacking {{ allocation, raw }} = c0; deallocate(allocation, raw); true }}, }} }}
fn run(c: bool, n: usize) -> unit {{
 match try_allocate_one<N>() {{ None => {{ unit }}, Some(g1) => {{
  let OneBacking {{ allocation, raw }} = g1; let ap = allocation; let sp = into_slot<N>(raw); let d = lifetime_domain();{dd}
  let p = loan_read(d) {{ |z| initialize(sp, {I%1}, z) }};
  match try_allocate_one<N>() {{ None => {{ unit }}, Some(g2) => {{
   let OneBacking {{ allocation, raw }} = g2; let aq = allocation; let sq = into_slot<N>(raw);
   let q = loan_read({qd}) {{ |z| initialize(sq, {I%2}, z) }};
   {body}
   {endq} unit }}, }};
  {after}
  let ep = loan_exclusive_read(d) {{ |z| destroy(p, z) }}; deallocate(ap, erase_slot<N>(ep)); finalize_domain(d);{fd} unit }}, }}
}}
fn main() -> unit {{ run(true, usize(3)); run(false, usize(0)); unit }}'''
P='Option<ptr<N>>'
LK=f'let k = if (c) {{ {P}::Some(p) }} else {{ {P}::Some(q) }};'
RD=lambda dom='d':f'let o = loan_read({dom}) {{ |z| match k {{ None => {{ u16(0) }}, Some(t) => {{ let r = ref_from_ptr(read, t, z); read(r@v) }}, }} }};'
EQ='let eq = loan_exclusive_read(d) { |z| destroy(q, z) };'
w('join_if_ok',two('',LK+RD()+' if (c) { assert(o == u16(1)); unit } else { assert(o == u16(2)); unit };'))
w('join_none_ok',two('',f'let k = if (c) {{ {P}::Some(p) }} else {{ {P}::None }};'+RD()))
w('join_field_ok',two('',f'loan_read(d) {{ |z| let r = ref_from_ptr(write, p, z); store(r@next, {P}::Some(q)) }}; loan_read(d) {{ |z| let r = ref_from_ptr(write, q, z); store(r@next, {P}::Some(p)) }}; let k = if (c) {{ loan_read(d) {{ |z| let r = ref_from_ptr(read, p, z); read(r@next) }} }} else {{ loan_read(d) {{ |z| let r = ref_from_ptr(read, q, z); read(r@next) }} }};'+RD()))
w('join_call_ok',two(f'fn see(k: {P}, {L}) -> u16 {{ match k {{ None => {{ u16(0) }}, Some(t) => {{ let r = ref_from_ptr(read, t, s); read(r@v) }}, }} }}',LK+'let o = loan_read(d) { |z| see(k, z) }; assert(o <= u16(2));'))
w('join_pickfn_ok',two(f'fn pick(c: bool, a: {P}, b: {P}) -> {P} {{ if (c) {{ a }} else {{ b }} }}',f'let k = pick(c, {P}::Some(p), {P}::Some(q));'+RD()))
w('join_write_ok',two('',LK+'loan_read(d) { |z| match k { None => { unit }, Some(t) => { let r = ref_from_ptr(write, t, z); store(r@v, u16(9)) }, } };'))
w('join_cond_store_ok',two('',f'loan_read(d) {{ |z| let r = ref_from_ptr(write, p, z); if (c) {{ store(r@next, {P}::Some(q)); unit }} else {{ unit }} }}; let k = loan_read(d) {{ |z| let r = ref_from_ptr(read, p, z); read(r@next) }};'+RD()+f'loan_read(d) {{ |z| let r = ref_from_ptr(write, p, z); store(r@next, {P}::None) }};'))
w('join_stale_BAD',two('',LK+EQ+RD()+' deallocate(aq, erase_slot<N>(eq));',endq=''))
w('join_stale_other_BAD',two('',LK,after='').replace('  \n','').replace(' unit }, };\n',' unit }, };\n'))  # valid control: link unused after free
w('join_wrongdom_BAD',two('',LK+RD(),dom2=True,qd='d2'))
w('join_wrongdom2_BAD',two('',LK+RD('d2'),dom2=True))
w('join_call_stale_BAD',two(f'fn see(k: {P}, {L}) -> u16 {{ match k {{ None => {{ u16(0) }}, Some(t) => {{ let r = ref_from_ptr(read, t, s); read(r@v) }}, }} }}',LK+EQ+'let o = loan_read(d) { |z| see(k, z) }; deallocate(aq, erase_slot<N>(eq));',endq=''))
w('join_reuse_BAD',two('',LK+EQ+'let q2 = loan_read(d) { |z| initialize(eq, N { v: u16(7), next: Option<ptr<N>>::None, prev: Option<ptr<N>>::None }, z) };'+RD()+'let e3 = loan_exclusive_read(d) { |z| destroy(q2, z) }; deallocate(aq, erase_slot<N>(e3));',endq=''))
w('join_field_stale_BAD',two('',f'loan_read(d) {{ |z| let r = ref_from_ptr(write, p, z); store(r@next, {P}::Some(q)) }};',after=f'let k = loan_read(d) {{ |z| let r = ref_from_ptr(read, p, z); read(r@next) }};'+RD()))
w('join_escape_BAD',two('',LK+'let rr = loan_read(d) { |z| match k { None => { ref_from_ptr(read, p, z) }, Some(t) => { ref_from_ptr(read, t, z) }, } };'))
w('join_conflict_BAD',two('',LK+'loan_read(d) { |z| let wr = ref_from_ptr(write, q, z); match k { None => { unit }, Some(t) => { let r = ref_from_ptr(read, t, z); let x = read(r@v); store(wr@v, x) }, } };'))
# --- link helpers through functions
INS=f'fn link(a: ptr<N>, b: ptr<N>, {L}) -> unit {{ let x = ref_from_ptr(write, a, s); let y = ref_from_ptr(write, b, s); store(x@next, {P}::Some(b)); store(y@prev, {P}::Some(a)) }}\nfn unlink(a: ptr<N>, {L}) -> unit {{ let x = ref_from_ptr(write, a, s); store(x@next, {P}::None) }}\nfn nextv(a: ptr<N>, {L}) -> u16 {{ let x = ref_from_ptr(read, a, s); match read(x@next) {{ None => {{ u16(0) }}, Some(t) => {{ let r = ref_from_ptr(read, t, s); read(r@v) }}, }} }}'
CALL='loan_read(d) { |z| link(p, q, z) };'
SEE='let o = loan_read(d) { |z| nextv(p, z) };'
w('fn_link_ok',two(INS,CALL+SEE+'assert(o == u16(2)); loan_read(d) { |z| unlink(p, z) };',after=SEE+'assert(o == u16(0));'))
w('fn_link_stale_BAD',two(INS,CALL+SEE,after=SEE))
w('fn_link_wrongdom_BAD',two(INS,CALL,dom2=True,qd='d2'))
w('fn_link_early_ok',two(INS+f'\nfn tryl(a: ptr<N>, b: ptr<N>, on: bool, {L}) -> unit {{ if (on) {{ link(a, b, s); return unit; }} else {{ unit }}; unlink(a, s) }}','loan_read(d) { |z| tryl(p, q, c, z) };'+SEE+' loan_read(d) { |z| unlink(p, z) };'))
w('fn_link_early_stale_BAD',two(INS+f'\nfn tryl(a: ptr<N>, b: ptr<N>, on: bool, {L}) -> unit {{ if (on) {{ link(a, b, s); return unit; }} else {{ unit }}; unlink(a, s) }}','loan_read(d) { |z| tryl(p, q, c, z) };',after=SEE))
w('fn_same_actual_BAD',two(INS,'loan_read(d) { |z| link(p, p, z) };'))
w('fn_find_ok',two(INS+f'\nfn nx(a: ptr<N>, {L}) -> {P} {{ let x = ref_from_ptr(read, a, s); read(x@next) }}',CALL+'let k = loan_read(d) { |z| nx(p, z) };'+RD()+'assert(o == u16(2)); loan_read(d) { |z| unlink(p, z) };'))
w('loop_walk_ok',two(INS,CALL+f'let t = loan_read(d) {{ |z| loop (cur = {P}::Some(p), i = usize(0)) {{ match cur {{ None => {{ break i; }}, Some(x) => {{ let r = ref_from_ptr(read, x, z); if (i < usize(5)) {{ continue(read(r@next), i + usize(1)); }} else {{ break i; }} }}, }} }} }}; assert(t == usize(2)); loan_read(d) {{ |z| unlink(p, z) }};'))
