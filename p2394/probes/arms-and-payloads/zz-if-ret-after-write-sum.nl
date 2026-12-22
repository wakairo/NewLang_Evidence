sum S { None0, One(u8) }
fn f(p: ref<write,S>, k: bool) -> u8 { let o = replace(p, S::None0); if (k) { return u8(5); } else { unit }; u8(1) }
fn main() -> unit { let s = S::One(u8(5)); let a = loan_write(s) { |r| f(r, true) }; assert(a == u8(5)); unit }
