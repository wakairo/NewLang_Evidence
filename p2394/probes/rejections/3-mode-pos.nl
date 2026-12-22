sum S { A, B(u8), C }
fn h(p: ref<write,u8>) -> u8 { replace(p, u8(5)) }
fn f(r: ref<write,S>) -> u8 { match r { A => { return u8(9); }, B(p) => { h(p) }, C => { u8(3) }, } }
fn main() -> unit { let s = S::B(u8(5)); let v = loan_write(s) { |r| f(r) }; assert(v == u8(5)); let n = S::A; let u = loan_write(n) { |r| f(r) }; assert(u == u8(9)); unit }
