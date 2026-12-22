sum U { A, B(u8) }
fn f(x: u8) -> u8 { let n = loop (n = usize(0)) { if (n < usize(3)) { continue(n + usize(1)); } else { break n; } }; let s = U::B(x); match s { A => { u8(2) }, B(v) => { v } } }
fn main() -> unit { let a = f(u8(1)); let b = f(u8(2)); unit }
