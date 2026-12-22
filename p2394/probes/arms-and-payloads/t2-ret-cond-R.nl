struct Pair { a: u8, b: u8 }
sum In { Lo, Hi(u8) }
sum S { None0, One(u8), Two(Pair), Three(In), Four(usize) }
fn f(r: ref<read,S>) -> u8 { let z = match r { None0 => { u8(9) }, One(p) => { let v = read(p); if (v == u8(5)) { return u8(5); } else { unit }; u8(90) }, Two(p) => { u8(2) }, Three(p) => { u8(3) }, Four(p) => { u8(4) }, }; z }
fn g(s: S) -> u8 { loan_read(s) { |r| f(r) } }
fn main() -> unit {
    let s0 = S::None0; let v0 = g(s0); assert(v0 == u8(9));
    let s1 = S::One(u8(5)); let v1 = g(s1); assert(v1 == u8(5));
    let s2 = S::Four(usize(9)); let v2 = g(s2); assert(v2 == u8(4));
    let s3 = S::One(u8(6)); let v3 = g(s3); assert(v3 == u8(90));
    unit
}
