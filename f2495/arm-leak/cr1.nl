fn g(a: usize, b: usize) -> usize { let z = if (b != usize(0)) { a % b } else { return usize(0); }; z }
fn f(a: usize, b: usize) -> usize { let n = g(a, b); if (n <= a) { b - usize(1) } else { usize(0) } }
fn main() -> unit { unit }
