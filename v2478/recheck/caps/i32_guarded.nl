fn add(a: i32, b: i32) -> i32 { if (a < i32(1000)) { if (b < i32(1000)) { if (a > i32(-1000)) { if (b > i32(-1000)) { a + b } else { i32(0) } } else { i32(0) } } else { i32(0) } } else { i32(0) } }
fn main() -> unit { let x = add(i32(2), i32(3)); assert(x == i32(5)); unit }
