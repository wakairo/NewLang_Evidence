sum R { At(usize), Partial, Wrong }
fn f(s: span<read,u8>, a: usize, c: u8) -> R { if (a >= len(s)) { return R::Partial; } else { unit }; if (read(element(s, a)) == c) { R::At(a + usize(1)) } else { R::Wrong } }
export(c) fn g(nonnull s: span<read,u8>, a: usize) -> usize { match f(s, a, u8(3)) { At(n) => { n }, Partial => { usize(0) }, Wrong => { a + usize(1) }, } }
