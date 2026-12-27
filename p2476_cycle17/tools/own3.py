from own2h import *
W="{ |x| let r = ref_from_ptr(write, %s, x); replace(r@payload, u8(9)) }"
P={'p with l.d':("loan_read(l.d) "+W%'p'),'l.p with l.d':("loan_read(l.d) "+W%'l.p'),'l@d':("loan_read(l@d) "+W%'p')}
for n,w in P.items():
    go('plain '+n,f"let old = {w}; end(l, u8(9));")
    go('one arm '+n,f"let m = if ({I}) {{ let old = {w}; l }} else {{ l }}; end(m, u8(7));",good=False)
    go('one arm, any '+n,f"let m = if ({I}) {{ let old = {w}; l }} else {{ l }}; any(m);",helps="fn any(l: Lease) -> unit { let Lease { p, a, d } = l; let e = loan_exclusive_read(d) { |x| destroy(p, x) }; let f = erase_slot<Node>(e); finalize_domain(d); deallocate(a, f); unit }\n")
    go('both arms same '+n,f"let m = if ({I}) {{ let old = {w}; l }} else {{ let old = {w}; l }}; end(m, u8(9));")
go('loan outlives','let m = if (n < usize(2)) { l } else { l }; let Lease { p: p2, a: a2, d: d2 } = m; let r = loan_read(d2) { |x| ref_from_ptr(read, p2, x) }; end(Lease { p: p2, a: a2, d: d2 }, u8(7));',good=False)
go('loan outlives, control','let m = if (n < usize(2)) { l } else { l }; let Lease { p: p2, a: a2, d: d2 } = m; let r = loan_read(d2) { |x| let q = ref_from_ptr(read, p2, x); read(q@payload) }; end(Lease { p: p2, a: a2, d: d2 }, u8(7));')
