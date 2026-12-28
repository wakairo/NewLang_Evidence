struct B { d: LifetimeDomain, n: usize }
export(c) fn go(a: usize) -> usize { let b = B { d: lifetime_domain(), n: usize(1) }; loop (i = usize(0)) { if (i < usize(3)) { loan_write(b@n) { |r| store(r, i) }; continue(i + usize(1)); } else { let B { d: d, n: n } = b; finalize_domain(d); return usize(9); } } }
