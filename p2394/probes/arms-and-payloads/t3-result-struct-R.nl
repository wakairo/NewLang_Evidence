struct Pair { a: u8, b: u8 }
sum In { Lo, Hi(u8) }
sum S { None0, One(u8), Two(Pair), Three(In), Four(usize) }
fn h(p: ref<read,Pair>) -> Pair { read(p) }
fn f(r: ref<read,S>) -> u8 { match r { None0 => { u8(0) }, One(p) => { u8(1) }, Two(p) => { let z = h(p); z@b }, Three(p) => { u8(1) }, Four(p) => { u8(1) }, } }
fn main() -> unit {
    let s0 = S::None0; let v0 = loan_read(s0) { |r| f(r) }; assert(v0 == u8(0));
    let s1 = S::Two(Pair { a: u8(6), b: u8(7) }); let v1 = loan_read(s1) { |r| f(r) }; assert(v1 == u8(7));
    unit
}
