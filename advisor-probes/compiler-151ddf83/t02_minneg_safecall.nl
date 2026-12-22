fn f(a: i8, b: i8) -> i8 { let d = if (b < i8(0)) { b } else { i8(1) }; a / d }
fn main() -> unit { let z = f(i8(4), i8(-2)); unit }
