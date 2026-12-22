sum U { A, B(u8) }
fn f(x: u8, c: bool) -> u8 { let i = if (x < u8(1)) { u8(1) } else { x }; let s = if (c) { U::A } else { U::B(i) }; loan_write(s) { |r| match r { A => { unit }, B(v) => { store(v, x) } } }; match s { A => { u8(2) }, B(v) => { u8(100) / v } } }
fn main() -> unit { unit }
