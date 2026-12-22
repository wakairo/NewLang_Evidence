fn f(x: i32) -> i32 { let d = if (x == i32(0)) { i32(1) } else { x }; i32(9) / d }
fn main() -> unit { let q0 = f(i32(0)); assert(q0 == i32(9)); let q1 = f(i32(3)); assert(q1 == i32(3)); unit }
