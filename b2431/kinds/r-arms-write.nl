struct P { a: u8, b: u8 }
sum S { A, B(u8) }
fn get(r: ref<read,u8>) -> u8 { read(r) }
fn put(r: ref<write,u8>, v: u8) -> unit { store(r, v); unit }
fn mk(c: bool) -> S { if (c) { S::B(u8(3)) } else { S::A } }
fn b3() -> S { S::B(u8(3)) }
fn f(c: bool) -> u8 { let x = u8(9); let y = u8(4); loan_write(x) { |r| loan_write(y) { |s| if (c) { store(r, u8(3)) } else { store(s, u8(3)) } } }; x }
fn main() -> unit { let o = f(true); assert(o == u8(3)); unit }
