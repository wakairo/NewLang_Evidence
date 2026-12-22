fn f(x: usize) -> usize { if (x == usize(0)) { usize(9) / usize(1) } else { usize(9) / x } }
fn main() -> unit { let q0 = f(usize(0)); assert(q0 == usize(9)); let q1 = f(usize(3)); assert(q1 == usize(3)); unit }
