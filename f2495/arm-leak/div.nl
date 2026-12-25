fn f(a: usize, b: usize) -> usize {
    let n = if (a <= usize(7)) { a / usize(2) } else { usize(0) };
    if (n <= b) { usize(7) - a } else { usize(0) }
}
fn main() -> unit { unit }
