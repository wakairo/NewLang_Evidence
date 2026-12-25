fn g(a: usize, b: usize) -> usize { let z = if (b != usize(0)) { a % b } else { return a; }; let y = z; return y; }
fn h(a: usize, b: usize) -> usize { let y = g(a, b); y }
fn f(a: usize, b: usize) -> usize { let n = h(a, b); if (n <= a) { b - usize(1) } else { usize(0) } }
fn main() -> unit { unit }
