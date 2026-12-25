fn g(a: usize, b: usize) -> usize { let z = if (b != usize(0)) { a % b } else { usize(0) }; z }
fn f(a: usize, b: usize) -> usize {
    let n = g(a, b);
    if (n <= a) { b - usize(1) } else { usize(0) }
}
fn main() -> unit { loop (i = usize(0)) { if (i < usize(3)) { let x = f(usize(9), i); continue(i + usize(1)); } else { break unit; } } }
