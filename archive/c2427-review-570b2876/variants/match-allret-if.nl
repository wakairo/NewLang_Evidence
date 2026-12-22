sum S { A, B }
fn f(c: bool, s: S, x: u8) -> u8 { match s { A => { if (c) { return u8(1); } else { return x; } }, B => { unit }, }; x }
fn main() -> unit { let a = f(false, S::A, u8(4)); assert(a == u8(4)); unit }
