struct P { a: usize, b: usize }
fn f(p: P) -> usize {
    if (p.a < 10) { p.a + 1 } else { 0 }
}
