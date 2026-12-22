struct P { a: u8, b: u8 }
sum S { A, B(u8) }
fn put(q: ref<write,u8>, v: u8) -> unit { store(q, v); unit }
fn f() -> unit { let h = u8(7); loan_read(h) { |g| let z = P { a: u8(1), b: u8(2) }; let r = loan_write(z) { |w| loop (n = u8(0)) { if (n < u8(2)) { store(w, P { a: u8(5), b: u8(6) }); continue(n + u8(1)); } else { break unit; } } }; assert(z@a == u8(5)) } }
fn main() -> unit { f(); unit }
