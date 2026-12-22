fn f(p: ref<write,u8>, k: bool) -> u8 { let o = replace(p, u8(50)); if (k) { return o; } else { unit }; u8(1) }
fn main() -> unit { let s = u8(5); let a = loan_write(s) { |r| f(r, true) }; assert(a == u8(5)); assert(s == u8(50)); unit }
