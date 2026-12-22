fn f(x: usize) -> usize { if (x < usize(9)) { let a = x; let b = a; b + usize(1) } else { usize(10) } }
fn main() -> unit { let q0 = f(usize(3)); assert(q0 == usize(4)); let q1 = f(usize(8)); assert(q1 == usize(9)); let q2 = f(usize(9)); assert(q2 == usize(10)); let q3 = f(usize(110)); assert(q3 == usize(10)); unit }
