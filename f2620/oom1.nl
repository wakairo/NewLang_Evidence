fn h(n: usize, m: usize) -> usize { if (n < m) { n } else { m } }
fn f(a: ref<write,usize>, n: usize, m: usize, c: bool) -> usize { store(a, m); if (c) { return n; } else { unit }; h(m, m) }
export(c) fn go(n: usize, m: usize, c: bool) -> usize { let x = usize(1); let k = loan_write(x) { |p| f(p, n, m, c) }; usize(9) / x }
