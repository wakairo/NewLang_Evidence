sum S { A, B(u8), C }
fn h(p: ref<read,u8>) -> ref<read,u8> { p }
fn f(r: ref<read,S>) -> u8 { match r { A => { return u8(9); }, B(p) => { let q = h(p); read(q) }, C => { u8(3) }, } }
fn main() -> unit { let s = S::B(u8(5)); let v = loan_read(s) { |r| f(r) }; assert(v == u8(5)); let n = S::A; let u = loan_read(n) { |r| f(r) }; assert(u == u8(9)); unit }
