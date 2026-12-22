struct P { a: u8, b: u8 }
sum S { A, B(u8) }
fn put(q: ref<write,u8>, v: u8) -> unit { store(q, v); unit }
fn f() -> unit { let h = u8(7); loan_read(h) { |g|  let r = loop (n = u8(0), v = true) { if (n < u8(2)) {  continue(n + u8(1), false); } else { break v; } }; if (r) { assert(u8(0) == u8(1)) } else { unit } } }
fn main() -> unit { f(); unit }
