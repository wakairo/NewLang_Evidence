sum S { A, B(u8) }
fn f(x: u8) -> u8 { let s = if (x < u8(9)) { S::B(x) } else { S::B(u8(255)) }; match s { A => { u8(0) }, B(v) => { v + u8(1) } } }
fn main() -> unit {  unit }
