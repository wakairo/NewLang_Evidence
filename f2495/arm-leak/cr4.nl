fn g(a: usize, b: usize) -> usize { let z = if (b != usize(0)) { a % b } else { return a; }; z }
fn f(a: usize, b: usize, c: bool) -> usize { let n = if (c) { let q = g(a, b); q } else { usize(0) }; if (n <= a) { b - usize(1) } else { usize(0) } }
fn main() -> unit { unit }
