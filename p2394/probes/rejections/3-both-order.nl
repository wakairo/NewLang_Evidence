sum S { A, B(u8), C }
fn k(p: ref<write,u8>, r: ref<write,S>) -> u8 { let x = read(p); let o = replace(r, S::A); x }
fn f(r: ref<write,S>) -> u8 { match r { A => { return u8(9); }, B(p) => { k(p, r) }, C => { u8(3) }, } }
fn main() -> unit { let s = S::B(u8(5)); let v = loan_write(s) { |r| f(r) }; assert(v == u8(5)); let n = S::A; let u = loan_write(n) { |r| f(r) }; assert(u == u8(9)); unit }
