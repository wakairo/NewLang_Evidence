fn f(c: bool) -> i32 { let a = i32(3); let i = if (c) { a } else { a }; i + i32(1) }
fn main() -> unit { let q1 = f(true); assert(q1 == i32(4)); unit }
