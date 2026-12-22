struct Pair { a: u8, b: u8 }
sum In { Lo, Hi(u8) }
sum S { None0, One(u8), Two(Pair), Three(In), Four(usize) }
fn g(r: ref<read,S>) -> u8 { match r { None0 => { u8(0) }, One(p) => { read(p) }, Two(_) => { u8(1) }, Three(_) => { u8(1) }, Four(_) => { u8(1) }, } }
fn f(r: ref<write,S>, k: bool) -> u8 { let z = match r { None0 => { return u8(9); }, One(p) => { let o = replace(p, u8(50)); if (k) { return o; } else { unit }; u8(1) }, Two(p) => { u8(2) }, Three(p) => { u8(3) }, Four(p) => { u8(4) }, }; z }
fn main() -> unit { let s = S::One(u8(5)); let a = loan_write(s) { |r| f(r, true) }; assert(a == u8(5)); let b = loan_read(s) { |r| g(r) }; assert(b == u8(50));
 let t = S::One(u8(6)); let c = loan_write(t) { |r| f(r, false) }; assert(c == u8(1)); let d = loan_read(t) { |r| g(r) }; assert(d == u8(50));
 let n = S::None0; let e = loan_write(n) { |r| f(r, false) }; assert(e == u8(9)); let h = loan_read(n) { |r| g(r) }; assert(h == u8(0)); unit }
