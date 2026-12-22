fn f(x: i8) -> i8 { let d = if (x > i8(0)) { x } else { return i8(4); }; i8(12) / d }
fn main() -> unit { let q = f(i8(3)); assert(q == i8(4)); unit }
