fn f(x: i8) -> i8 { let d = if (x == i8(0)) { i8(1) } else { x }; i8(9) / d }
fn main() -> unit { let q0 = f(i8(0)); assert(q0 == i8(9)); let q1 = f(i8(3)); assert(q1 == i8(3)); unit }
