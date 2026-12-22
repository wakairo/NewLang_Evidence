struct Pair { a: u8, b: u8 }
sum In { Lo, Hi(u8) }
sum S { None0, One(u8), Two(Pair), Three(In), Four(usize) }
fn f(r: ref<read,S>) -> u8 { match r { None0 => { return u8(9); }, One(p) => { read(p) }, Two(p) => { u8(2) }, Three(p) => { match p { Lo => { return u8(30); }, Hi(q) => { read(q) }, } }, Four(p) => { u8(4) }, } }
fn g(s: S) -> u8 { loan_read(s) { |r| f(r) } }
fn main() -> unit {
    let s0 = S::None0; let v0 = g(s0); assert(v0 == u8(9));
    let s1 = S::One(u8(5)); let v1 = g(s1); assert(v1 == u8(5));
    let s2 = S::Four(usize(9)); let v2 = g(s2); assert(v2 == u8(4));
    let s3 = S::Three(In::Lo); let v3 = g(s3); assert(v3 == u8(30));
    let s4 = S::Three(In::Hi(u8(31))); let v4 = g(s4); assert(v4 == u8(31));
    unit
}
