sum S { A, B(u8) }
fn f(s: S) -> u8 { let i = match s { A => { u8(3) }, B(v) => { u8(4) } }; i + u8(1) }
fn main() -> unit { let q1 = f(S::A); assert(q1 == u8(4)); unit }
