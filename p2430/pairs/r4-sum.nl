sum S { A, B(u8) }
fn f(x: u8) -> u8 { if (x < u8(9)) { let s = S::B(x); match s { A => { u8(0) }, B(v) => { v + u8(1) } } } else { u8(10) } }
fn main() -> unit { let q1 = f(u8(3)); assert(q1 == u8(4)); let q2 = f(u8(200)); assert(q2 == u8(10)); unit }
