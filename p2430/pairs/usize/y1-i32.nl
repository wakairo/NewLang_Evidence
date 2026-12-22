fn f(x: i32) -> i32 { if (i32(0) < x) { if (x < i32(9)) { let d = x + i32(1); i32(16) / d } else { i32(1) } } else { i32(0) } }
fn main() -> unit { let q0 = f(i32(3)); assert(q0 == i32(4)); unit }
