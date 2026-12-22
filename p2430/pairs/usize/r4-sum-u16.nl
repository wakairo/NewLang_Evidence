sum S { A, B(u16) }
fn f(x: u16) -> u16 { if (x < u16(9)) { let s = S::B(x); match s { A => { u16(0) }, B(v) => { v + u16(1) } } } else { u16(10) } }
fn main() -> unit { let q1 = f(u16(3)); assert(q1 == u16(4)); let q2 = f(u16(100)); assert(q2 == u16(10)); unit }
