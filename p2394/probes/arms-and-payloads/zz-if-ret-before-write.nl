sum S { None0, One(u8) }
fn f(r: ref<write,S>, k: bool) -> u8 { match r { None0 => { u8(9) }, One(p) => { if (k) { return u8(5); } else { unit }; let o = replace(p, u8(50)); o }, } }
fn main() -> unit { let s = S::One(u8(5)); let a = loan_write(s) { |r| f(r, true) }; assert(a == u8(5)); unit }
