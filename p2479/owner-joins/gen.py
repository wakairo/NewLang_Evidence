D='LifetimeDomain'
L='struct L { d: LifetimeDomain, n: u8 }\n'
T='match try_allocate_one<u16>() { None => { %s }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); %s }, }'
C='let q = f(lifetime_domain(), lifetime_domain(), %s); finalize_domain(q)'
W={}
def m(k,f,c): W[k]=f+'\nfn main() -> unit { '+c+' }\n'
A='fn f(a: LifetimeDomain, b: LifetimeDomain, c: bool) -> LifetimeDomain { '
m('p1_if_function',A+'if (c) { finalize_domain(b); a } else { finalize_domain(a); b } }',C%'true')
m('p2_exits',A+'if (c) { finalize_domain(b); return a; } else { unit }; finalize_domain(a); b }',C%'true')
m('p3_direct','','let a = lifetime_domain(); let b = lifetime_domain(); let c = '+T%('false','true')+'; let q = if (c) { finalize_domain(b); a } else { finalize_domain(a); b }; finalize_domain(q)')
P='fn f(p: L, c: bool) -> L { '
CL='let L { d, n } = f(L { d: lifetime_domain(), n: u8(3) }, true); finalize_domain(d)'
m('p4_rebuild_if',L+P+'let L { d, n } = p; if (c) { L { d: d, n: u8(1) } } else { L { d: d, n: u8(2) } } }',CL)
m('p5_rebuild_exits',L+P+'if (c) { let L { d, n } = p; return L { d: d, n: u8(1) }; } else { unit }; p }',CL)
F='fn f(d: LifetimeDomain) -> LifetimeDomain { %s }'; CF='finalize_domain(f(lifetime_domain()))'
m('o1_same_owner',F%(T%('d','d')),CF)
m('o2_same_direct','','let d = lifetime_domain(); let q = '+T%('d','d')+'; finalize_domain(q)')
m('o3_same_product',L+'fn f(p: L) -> L { '+T%('p','p')+' }','let L { d, n } = f(L { d: lifetime_domain(), n: u8(3) }); finalize_domain(d)')
m('r1_new_on_failure',F%('let e = '+T%('finalize_domain(d); return lifetime_domain();','unit')+'; d'),CF)
m('r2_other_on_failure',F%('let z = lifetime_domain(); let e = '+T%('finalize_domain(d); return z;','unit')+'; finalize_domain(z); d'),CF)
for k,v in W.items(): open(k+'.nl','w').write(v)
