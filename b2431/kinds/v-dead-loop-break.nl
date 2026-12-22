struct P { a: u8, b: u8 }
sum S { A, B(u8) }
fn get(r: ref<read,u8>) -> u8 { read(r) }
fn put(r: ref<write,u8>, v: u8) -> unit { store(r, v); unit }
fn mk(c: bool) -> S { if (c) { S::B(u8(3)) } else { S::A } }
fn b3() -> S { S::B(u8(3)) }
fn f(c: bool) -> u8 { let s = loop (n = u8(0)) { if (n < u8(2)) { continue(n + u8(1)); } else { break S::B(u8(3)); } }; match s { A => { let z = u8(0); u8(9) / z }, B(v) => { v } } }
fn main() -> unit { let o = f(true); assert(o == u8(3)); unit }
