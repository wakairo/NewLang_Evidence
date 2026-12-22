fn f(x: usize) -> usize { let i = if (x < usize(9)) { usize(1) } else { usize(9) }; usize(9) / i }
fn main() -> unit { let q1 = f(usize(1)); assert(q1 == usize(9)); unit }
