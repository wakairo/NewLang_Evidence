sum S { None0, One(unit) }
fn f(r: ref<read,S>) -> u8 { match r { None0 => { u8(1) }, One(p) => { let q = read(p); u8(2) }, } }
fn main() -> unit { let s = S::One(unit); let a = loan_read(s) { |r| f(r) }; assert(a == u8(2)); unit }
