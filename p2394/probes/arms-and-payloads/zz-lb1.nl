sum S { None0, One(u8) }
fn f(r: ref<read,S>) -> u8 { loop (i = usize(0)) { match r { None0 => { break u8(9); }, One(p) => { if (i < usize(2)) { continue(i + usize(1)); } else { break u8(5); } }, } } }
fn main() -> unit { let s = S::One(u8(5)); let a = loan_read(s) { |r| f(r) }; assert(a == u8(5)); unit }
