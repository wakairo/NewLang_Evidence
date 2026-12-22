sum S { A, B(u16) }
fn f(s: S) -> u16 { let i = match s { A => { u16(3) }, B(v) => { u16(4) } }; i + u16(1) }
fn main() -> unit { let q1 = f(S::A); assert(q1 == u16(4)); unit }
