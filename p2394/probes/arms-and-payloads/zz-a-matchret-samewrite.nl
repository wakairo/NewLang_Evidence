sum S { None0, One(u8) }
sum M { X, Y }
fn f(p: ref<write,S>, m: M) -> u8 { match m { X => { let o = replace(p, S::None0); return u8(5); }, Y => { let o = replace(p, S::None0); u8(1) }, } }
fn main() -> unit { let s = S::One(u8(5)); let a = loan_write(s) { |r| f(r, M::Y) }; assert(a == u8(1)); unit }
