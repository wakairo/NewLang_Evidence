fn h(n: usize, m: usize) -> usize { if (n < m) { n } else { m } }
fn f(n: usize, m: usize, c: bool) -> usize { if (c) { return n; } else { unit }; h(m, m) }
export(c) fn go(n: usize, m: usize, c: bool) -> usize { n - f(n, m, c) }
