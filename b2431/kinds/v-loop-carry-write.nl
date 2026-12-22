struct P { a: u8, b: u8 }
sum S { A, B(u8) }
fn get(r: ref<read,u8>) -> u8 { read(r) }
fn put(r: ref<write,u8>, v: u8) -> unit { store(r, v); unit }
fn mk(c: bool) -> S { if (c) { S::B(u8(3)) } else { S::A } }
fn b3() -> S { S::B(u8(3)) }
fn f(c: bool) -> u8 { let s = loop (z = S::A, n = u8(0)) { if (n < u8(2)) { continue(S::B(u8(3)), n + u8(1)); } else { break z; } }; loan_write(s) { |r| match r { A => { unit }, B(p) => { store(p, u8(3)) } } }; match s { A => { u8(0) }, B(v) => { v } } }
fn main() -> unit { let o = f(true); assert(o == u8(3)); unit }
