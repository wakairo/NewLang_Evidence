sum S { A, B }
fn f(c: bool, s: S) -> u8 { if (c) { match s { A => { return u8(1); }, B => { return u8(2); }, } } else { return u8(3); } }
fn main() -> unit { let a = f(true, S::B); assert(a == u8(2)); unit }
