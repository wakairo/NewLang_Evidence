struct Pair { a: u8, b: u8 }
sum In { Lo, Hi(u8) }
sum S { None0, One(u8), Two(Pair), Three(In), Four(usize) }
fn h(p: ref<read,u8>) -> u8 { read(p) }
fn main() -> unit { let s = S::One(u8(5)); let y = loan_read(s) { |r| match r { None0 => { u8(0) }, One(p) => { h(p) }, Two(_) => { u8(1) }, Three(_) => { u8(1) }, Four(_) => { u8(1) }, } }; assert(y == u8(5)); unit }
