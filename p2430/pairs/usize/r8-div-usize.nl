fn f(x: usize) -> usize { let d = if (x == usize(0)) { usize(1) } else { x }; usize(9) / d }
fn main() -> unit { let q0 = f(usize(0)); assert(q0 == usize(9)); let q1 = f(usize(3)); assert(q1 == usize(3)); unit }
