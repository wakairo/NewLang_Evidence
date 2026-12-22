fn f(p: ref<write,u8>, k: bool) -> u8 { if (k) { return u8(5); } else { unit }; let o = replace(p, u8(50)); u8(1) }
fn main() -> unit { let s = u8(4); let a = loan_write(s) { |r| f(r, false) }; assert(a == u8(1)); assert(s == u8(50)); unit }
