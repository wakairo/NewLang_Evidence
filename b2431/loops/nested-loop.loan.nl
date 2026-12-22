struct P { a: u8, b: u8 }
sum S { A, B(u8) }
fn put(q: ref<write,u8>, v: u8) -> unit { store(q, v); unit }
fn f() -> unit { let h = u8(7); loan_read(h) { |g|  let r = loop (n = u8(0)) { if (n < u8(2)) { let i = loop (m = u8(0)) { if (m < u8(2)) {  continue(m + u8(1)); } else { break u8(1); } }; continue(n + u8(1)); } else { break n; } }; assert(r == u8(2)) } }
fn main() -> unit { f(); unit }
