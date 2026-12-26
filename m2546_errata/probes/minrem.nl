fn f(a: i8) -> i8 { a % i8(-1) }
fn main() -> unit { let x = f(i8(-128)); assert(x == i8(0)) }
