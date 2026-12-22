struct P { a: u8, b: u8 }
sum S { A, B(u8) }
fn get(r: ref<read,u8>) -> u8 { read(r) }
fn put(r: ref<write,u8>, v: u8) -> unit { store(r, v); unit }
fn mk(c: bool) -> S { if (c) { S::B(u8(3)) } else { S::A } }
fn b3() -> S { S::B(u8(3)) }
fn f(c: bool) -> u8 { let z = mk(c); let s = match z { A => { S::A }, B(q) => { S::B(q) } }; loan_write(s) { |r| match r { A => { unit }, B(p) => { store(p, u8(3)) } } }; match s { A => { u8(0) }, B(v) => { v } } }
fn main() -> unit { let o = f(true); assert(o == u8(3)); unit }
