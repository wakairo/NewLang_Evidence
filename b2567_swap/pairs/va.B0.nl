sum R { At(usize), Partial, Wrong }
fn f(s: span<read,u8>, a: usize, c: u8) -> R { if (a > usize(5)) { R::Partial } else { if (a > usize(3)) { R::Wrong } else { R::At(a) } } }
export(c) fn g(nonnull s: span<read,u8>, a: usize) -> usize { match f(s, a, u8(3)) { At(n) => { n }, Partial => { usize(0) }, Wrong => { a + usize(1) }, } }
