sum S { None0, One(u8) }
fn all(r: ref<write,S>, k: bool) -> u8 { if (k) { let a = replace(r, S::None0); return u8(1); } else { let b = replace(r, S::One(u8(8))); return u8(2); } }
fn main() -> unit { let s = S::One(u8(5)); let i = loan_write(s) { |r| all(r, true) }; assert(i == u8(1)); unit }
