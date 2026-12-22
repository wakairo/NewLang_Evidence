struct P { a: u8, b: u8 }
sum S { A, B(u8) }
fn put(q: ref<write,u8>, v: u8) -> unit { store(q, v); unit }
fn f() -> unit { let h = u8(7); loan_read(h) { |g| let k = S::B(u8(5)); let r = loop (n = u8(0), s = k) { if (n < u8(2)) {  continue(n + u8(1), s); } else { break s; } }; match r { A => { assert(u8(0) == u8(1)) }, B(v) => { assert(v == u8(5)) } } } }
fn main() -> unit { f(); unit }
