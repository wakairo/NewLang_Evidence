struct P { a: u8, b: u8 }
sum S { A, B(u8) }
fn put(q: ref<write,u8>, v: u8) -> unit { store(q, v); unit }
fn f() -> unit { let h = u8(7); loan_read(h) { |g| let z = P { a: u8(1), b: u8(2) }; let r = loop (n = usize(0)) { let go = n < usize(2); if (go) { let old = loan_write(z@a) { |w| replace(w, u8(5)) }; continue(n + usize(1)); } else { break n; } }; assert(z@a == u8(5)) } }
fn main() -> unit { f(); unit }
