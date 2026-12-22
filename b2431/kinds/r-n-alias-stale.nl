struct P { a: u8, b: u8 }
sum S { A, B(u8) }
fn get(r: ref<read,u8>) -> u8 { read(r) }
fn put(r: ref<write,u8>, v: u8) -> unit { store(r, v); unit }
fn mk(c: bool) -> S { if (c) { S::B(u8(3)) } else { S::A } }
fn b3() -> S { S::B(u8(3)) }
fn f(c: bool) -> u8 { let x = u8(3); loan_read(x) { |r| let v = read(r); assert(v < u8(4)); loan_write(x) { |w| store(w, u8(250)) }; read(r) + u8(10) } }
fn main() -> unit { let o = f(true); assert(o == u8(3)); unit }
