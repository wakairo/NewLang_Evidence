struct Pair { a: u8, b: u8 }
sum In { Lo, Hi(u8) }
sum S { None0, One(u8), Two(Pair), Three(In), Four(usize) }
fn h(p: ref<read,In>) -> u8 { match p { Lo => { return u8(1); }, Hi(q) => { let z = read(q); z }, } }
fn f(r: ref<read,S>) -> u8 { match r { None0 => { u8(0) }, One(p) => { u8(1) }, Two(p) => { u8(1) }, Three(p) => { h(p) }, Four(p) => { u8(1) }, } }
fn main() -> unit {
    let s0 = S::None0; let v0 = loan_read(s0) { |r| f(r) }; assert(v0 == u8(0));
    let s1 = S::Three(In::Hi(u8(8))); let v1 = loan_read(s1) { |r| f(r) }; assert(v1 == u8(8));
    let s2 = S::Three(In::Lo); let v2 = loan_read(s2) { |r| f(r) }; assert(v2 == u8(1));
    unit
}
