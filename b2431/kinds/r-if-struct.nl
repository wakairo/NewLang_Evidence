struct P { a: u8, b: u8 }
sum S { A, B(u8) }
fn get(r: ref<read,u8>) -> u8 { read(r) }
fn put(r: ref<write,u8>, v: u8) -> unit { store(r, v); unit }
fn mk(c: bool) -> S { if (c) { S::B(u8(3)) } else { S::A } }
fn b3() -> S { S::B(u8(3)) }
fn f(c: bool) -> u8 { let x = P { a: u8(3), b: u8(4) }; let y = x; loan_read(x) { |r| loan_read(y) { |s| let q = if (c) { r } else { s }; let g = read(q); g@a } } }
fn main() -> unit { let o = f(true); assert(o == u8(3)); unit }
