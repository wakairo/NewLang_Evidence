fn g(r: ref<read, usize>) -> usize { read(r) }
fn f(x: usize) -> usize { g(&x) }
