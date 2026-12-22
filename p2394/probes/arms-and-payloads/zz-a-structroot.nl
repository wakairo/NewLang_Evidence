struct S { a: u8, b: u8 }
fn f(p: ref<write,S>, k: bool) -> u8 { if (k) { return u8(5); } else { unit }; let o = replace(p, S { a: u8(1), b: u8(2) }); u8(1) }
fn main() -> unit { let s = S { a: u8(4), b: u8(4) }; let a = loan_write(s) { |r| f(r, false) }; assert(a == u8(1)); assert(s@a == u8(1)); unit }
