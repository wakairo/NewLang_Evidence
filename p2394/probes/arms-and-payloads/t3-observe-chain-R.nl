struct Pair { a: u8, b: u8 }
sum In { Lo, Hi(u8) }
sum S { None0, One(u8), Two(Pair), Three(In), Four(usize) }
fn g(r: ref<read,S>) -> u8 { match r { None0 => { u8(0) }, One(p) => { read(p) }, Two(_) => { u8(1) }, Three(_) => { u8(1) }, Four(_) => { u8(1) }, } }
fn k(p: ref<write,u8>, v: u8) -> u8 { replace(p, v) }
fn h(p: ref<write,u8>) -> u8 { k(p, u8(50)) }
fn f(r: ref<write,S>) -> u8 { match r { None0 => { u8(0) }, One(p) => { h(p) }, Two(_) => { u8(1) }, Three(_) => { u8(1) }, Four(_) => { u8(1) }, } }
fn main() -> unit { let s = S::One(u8(5)); let t = S::One(u8(60)); let a = loan_write(s) { |r| f(r) }; assert(a == u8(5));
 let b = loan_read(s) { |r| g(r) }; let c = loan_read(t) { |r| g(r) }; assert(b == u8(50)); assert(c == u8(60)); unit }
