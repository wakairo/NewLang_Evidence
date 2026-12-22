struct P { a: u8, b: u8 }
sum S { A, B(u8) }
fn put(q: ref<write,u8>, v: u8) -> unit { store(q, v); unit }
fn f() -> unit { let h = u8(7); loan_read(h) { |g| let z = Array<u8,2>{u8(1),u8(2)}; let r = loop (n = u8(0)) { if (n < u8(2)) { loan_write(z) { |a| let old = replace(element(array_span(a), usize(0)), u8(5)); unit }; continue(n + u8(1)); } else { break unit; } }; let e = loan_read(z) { |a| read(element(array_span(a), usize(0))) }; assert(e == u8(5)) } }
fn main() -> unit { f(); unit }
