struct P { a: u8, b: u8 }
sum S { A, B(u8) }
fn get(r: ref<read,u8>) -> u8 { read(r) }
fn put(r: ref<write,u8>, v: u8) -> unit { store(r, v); unit }
fn mk(c: bool) -> S { if (c) { S::B(u8(3)) } else { S::A } }
fn b3() -> S { S::B(u8(3)) }
fn f(c: bool) -> u8 { let x = Array<u8,2>{u8(3), u8(4)}; let y = x; loan_read(x) { |r| loan_read(y) { |s| let q = if (c) { r } else { s }; read(array_element(q, usize(0))) } } }
fn main() -> unit { let o = f(true); assert(o == u8(3)); unit }
