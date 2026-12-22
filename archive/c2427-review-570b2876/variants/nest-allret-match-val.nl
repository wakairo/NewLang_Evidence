sum S { A, B }
fn f(b: ref<read,S>, s: S, t: S, c: bool) -> u8 { let x = u8(1); match t { A => { let o = loan_write(x) { |w| replace(w, u8(5)) }; unit }, B => { match s { A => { match s { A => { return x; }, B => { return u8(3); }, } }, B => { return x; }, } }, }; x }
fn main() -> unit { let b = S::A; let a = loan_read(b) { |r| f(r, S::A, S::B, true) }; assert(a == u8(1)); let d = loan_read(b) { |r| f(r, S::A, S::A, true) }; assert(d == u8(5)); unit }
