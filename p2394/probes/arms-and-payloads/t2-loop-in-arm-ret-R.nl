struct Pair { a: u8, b: u8 }
sum In { Lo, Hi(u8) }
sum S { None0, One(u8), Two(Pair), Three(In), Four(usize) }
fn f(r: ref<read,S>) -> u8 { match r { None0 => { return u8(9); }, One(p) => { let v = read(p); let q = loop (i = usize(0)) { if (i < usize(2)) { continue(i + usize(1)); } else { break v; } }; return q; }, Two(p) => { u8(2) }, Three(p) => { u8(3) }, Four(p) => { u8(4) }, } }
fn g(s: S) -> u8 { loan_read(s) { |r| f(r) } }
fn main() -> unit {
    let s0 = S::None0; let v0 = g(s0); assert(v0 == u8(9));
    let s1 = S::One(u8(5)); let v1 = g(s1); assert(v1 == u8(5));
    let s2 = S::Four(usize(9)); let v2 = g(s2); assert(v2 == u8(4));
    unit
}
