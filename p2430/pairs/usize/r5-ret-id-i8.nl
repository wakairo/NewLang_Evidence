fn g(x: i8) -> i8 { x }
fn f(x: i8) -> i8 { if (x < i8(9)) { g(x) + i8(1) } else { i8(10) } }
fn main() -> unit { let q0 = f(i8(3)); assert(q0 == i8(4)); let q1 = f(i8(8)); assert(q1 == i8(9)); let q2 = f(i8(9)); assert(q2 == i8(10)); let q3 = f(i8(110)); assert(q3 == i8(10)); unit }
