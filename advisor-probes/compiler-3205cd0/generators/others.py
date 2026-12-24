def w(n,s): open(n+'.nl','w').write(s+'\n')
# member types
for n,t in [('ptr','ptr<Counter>'),('optscalar','Option<Cntr>'),('dom','LifetimeDomain'),('arr','[u8; 4]'),('prod','CounterAbcde'),('node','LinkedRecord')]:
    w('m_'+n,f'struct Counter {{ v: u8 }}\nstruct Cntr {{ v: u8 }}\nstruct CounterAbcde {{ v: u8 }}\nstruct LinkedRecord {{ v: u8, next: Option<ptr<LinkedRecord>> }}\nstruct Hold {{\n    n: u8,\n    fld: {t},\n}}\nfn main() -> unit {{ unit }}')
# early return on None
body='''let OneBacking { allocation, raw } = g; let own = allocation; let s0 = into_slot<TY>(raw); let d = lifetime_domain(); let p = loan_read(d) { |z| initialize(s0, IN, z) }; let e = loan_exclusive_read(d) { |z| destroy(p, z) }; deallocate(own, erase_slot<TY>(e)); finalize_domain(d);'''
for n,ty,ini,decl in [('u8','u8','u8(1)',''),('node','N','N { v: u8(1), next: Option<ptr<N>>::None }','struct N { v: u8, next: Option<ptr<N>> }\n')]:
    b=body.replace('TY',ty).replace('IN',ini)
    w(f'er_value_{n}',decl+f'fn main() -> unit {{\n let g = match try_allocate_one<{ty}>() {{\n        None => {{ return unit; }},\n        Some(x) => {{ x }},\n }};\n {b} unit }}')
    w(f'er_stmt_{n}',decl+f'fn main() -> unit {{\n match try_allocate_one<{ty}>() {{\n        None => {{ return unit; }},\n        Some(g) => {{ {b} unit }},\n }} }}')
    w(f'er_stmt_then_{n}',decl+f'fn main() -> unit {{\n match try_allocate_one<{ty}>() {{\n        None => {{ return unit; }},\n        Some(g) => {{ {b} unit }},\n }}; let y = u8(1); assert(y == u8(1)); unit }}')
    w(f'er_ptr_{n}',decl+f'fn main() -> unit {{\n let d = lifetime_domain(); let got = match try_allocate_one<{ty}>() {{\n        None => {{ finalize_domain(d); return unit; }},\n        Some(g) => {{ let OneBacking {{ allocation, raw }} = g; let own = allocation; let s0 = into_slot<{ty}>(raw); let p = loan_read(d) {{ |z| initialize(s0, {ini}, z) }}; let e = loan_exclusive_read(d) {{ |z| destroy(p, z) }}; deallocate(own, erase_slot<{ty}>(e)); u8(5) }},\n }}; finalize_domain(d); assert(got == u8(5)); unit }}')
    w(f'er_two_{n}',decl+f'fn main() -> unit {{\n match try_allocate_one<{ty}>() {{\n        None => {{ return unit; }},\n        Some(x) => {{ let OneBacking {{ allocation, raw }} = x; deallocate(allocation, raw) }},\n }};\n match try_allocate_one<{ty}>() {{\n        None => {{ return unit; }},\n        Some(g) => {{ {b} unit }},\n }} }}')
# stage-new negatives: bound outcome, named domain
al='let first = try_allocate_one<u8>(); let second = try_allocate_one<u32>();'
w('bo_leak_BAD','fn main() -> unit { let a = try_allocate_one<u32>(); unit }')
w('bo_leak_some_BAD','fn main() -> unit { let a = try_allocate_one<u32>(); match a { None => { unit }, Some(b) => { let OneBacking { allocation, raw } = b; unit }, } }')
w('bo_twice_BAD','fn main() -> unit { let a = try_allocate_one<u32>(); match a { None => { unit }, Some(b) => { let OneBacking { allocation, raw } = b; deallocate(allocation, raw) }, }; match a { None => { unit }, Some(b) => { let OneBacking { allocation, raw } = b; deallocate(allocation, raw) }, } }')
w('bo_mixfree_BAD','fn main() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(x) => { let OneBacking { allocation, raw } = x; let xa = allocation; let xr = raw; let a = try_allocate_one<u8>(); match a { None => { deallocate(xa, xr) }, Some(b) => { let OneBacking { allocation, raw } = b; deallocate(xa, raw); deallocate(allocation, xr) }, } }, } }')
w('bo_mix_ok','fn main() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(x) => { let OneBacking { allocation, raw } = x; let xa = allocation; let xr = raw; let a = try_allocate_one<u32>(); match a { None => { deallocate(xa, xr) }, Some(b) => { let OneBacking { allocation, raw } = b; deallocate(xa, xr); deallocate(allocation, raw) }, } }, } }')
w('bo_two_ok','fn main() -> unit { let a = try_allocate_one<u8>(); let c = try_allocate_one<u32>(); match a { None => { unit }, Some(x) => { let OneBacking { allocation, raw } = x; deallocate(allocation, raw) }, }; match c { None => { unit }, Some(b) => { let OneBacking { allocation, raw } = b; deallocate(allocation, raw) }, } }')
K='sum Keep { Held(LifetimeDomain), Empty }\n'
def nd(body,end='match k { Held(l) => { let e = loan_exclusive_read(l) { |z| destroy(p, z) }; deallocate(own, erase_slot<u8>(e)); finalize_domain(l) }, }',K='sum Keep { Held(LifetimeDomain), }\n'):
    return K+f'''fn main() -> unit {{ match try_allocate_one<u8>() {{ None => {{ unit }}, Some(g) => {{ let OneBacking {{ allocation, raw }} = g; let own = allocation; let s0 = into_slot<u8>(raw);
 let d = lifetime_domain(); let p = loan_read(d) {{ |z| initialize(s0, u8(7), z) }}; let k = Keep::Held(d);
 {body}
 {end} }}, }} }}'''
w('nd_read_ok',nd('let v = loan_read(k) { |w| match w { Held(s) => { let r = ref_from_ptr(read, p, s); read(r) }, } }; assert(v == u8(7));'))
w('nd_finalize_BAD',nd('loan_read(k) { |w| match w { Held(s) => { finalize_domain(s) }, } };'))
w('nd_destroy_BAD',nd('loan_read(k) { |w| match w { Held(s) => { let e = destroy(p, s); unit }, } };'))
w('nd_consume_in_loan_BAD',nd('loan_read(k) { |w| match w { Held(s) => { match k { Held(l) => { finalize_domain(l) }, } }, } };',end='let e = u8(0); unit'))
w('nd_escape_BAD',nd('let rr = loan_read(k) { |w| match w { Held(s) => { ref_from_ptr(read, p, s) }, } }; let v = read(rr);'))
w('nd_stale_BAD',nd('match k { Held(l) => { let e = loan_exclusive_read(l) { |z| destroy(p, z) }; deallocate(own, erase_slot<u8>(e)); let k2 = Keep::Held(l); let v = loan_read(k2) { |w| match w { Held(s) => { let r = ref_from_ptr(read, p, s); read(r) }, } }; match k2 { Held(m) => { finalize_domain(m) }, } }, }',end=''))
w('nd_wrongdom_BAD',nd('let d2 = Keep::Held(lifetime_domain()); let v = loan_read(d2) { |w| match w { Held(s) => { let r = ref_from_ptr(read, p, s); read(r) }, } }; match d2 { Held(m) => { finalize_domain(m) }, };'))
