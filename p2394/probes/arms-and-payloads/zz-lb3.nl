sum S { None0, One(u8) }
fn f(r: ref<read,S>) -> u8 { loop (i = usize(0)) { match r { None0 => { break u8(9); }, One(p) => { continue(i); }, } } }
fn main() -> unit { let s = S::One(u8(5)); let n = S::None0; let a = loan_read(n) { |r| f(r) }; assert(a == u8(9)); unit }
