struct S { n: u8, t: u8 }
fn f(i: u8) -> u8 { if (i < u8(10)) { let p = S { n: i, t: i }; let v = p@n; v + u8(1) } else { u8(0) } }
fn main() -> unit { let z = f(u8(3)); assert(z == u8(4)); unit }
