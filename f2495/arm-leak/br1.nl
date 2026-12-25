fn f(a: usize, b: usize) -> usize {
    let m = loop (i = usize(0)) { let n = if (b != usize(0)) { a % b } else { break usize(0); }; break n; };
    if (m <= a) { b - usize(1) } else { usize(0) }
}
fn main() -> unit { unit }
