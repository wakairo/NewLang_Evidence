fn f(a: usize, b: usize, n: usize) -> usize { assert(n < usize(1000)); if (a < n) { if (b < n) { let s = a + b; s + usize(1) } else { a } } else { b } }
fn main() -> unit { unit }
