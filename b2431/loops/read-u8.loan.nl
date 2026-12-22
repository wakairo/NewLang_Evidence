struct P { a: u8, b: u8 }
sum S { A, B(u8) }
fn put(q: ref<write,u8>, v: u8) -> unit { store(q, v); unit }
fn f() -> unit { let h = u8(7); loan_read(h) { |g| let z = u8(5); let r = loop (n = u8(0), v = u8(0)) { if (n < u8(2)) {  continue(n + u8(1), loan_read(z) { |w| read(w) }); } else { break v; } }; assert(r == u8(5)) } }
fn main() -> unit { f(); unit }
