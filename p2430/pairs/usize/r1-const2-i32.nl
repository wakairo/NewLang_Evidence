fn f(c: bool) -> i32 { let i = if (c) { i32(3) } else { i32(4) }; i + i32(1) }
fn main() -> unit { let q1 = f(true); assert(q1 == i32(4)); unit }
