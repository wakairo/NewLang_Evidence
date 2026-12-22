struct Pair { a: u8, b: u8 }
sum In { Lo, Hi(u8) }
sum S { None0, One(u8), Two(Pair), Three(In), Four(usize) }
fn h(p: ref<write,In>) -> u8 { let o = replace(p, In::Lo); match o { Lo => { u8(1) }, Hi(q) => { q }, } }
fn f(r: ref<write,S>) -> u8 { match r { None0 => { u8(0) }, One(p) => { u8(1) }, Two(p) => { u8(1) }, Three(p) => { h(p) }, Four(p) => { u8(1) }, } }
fn main() -> unit {
    let s0 = S::None0; let v0 = loan_write(s0) { |r| f(r) }; assert(v0 == u8(0));
    let s1 = S::Three(In::Hi(u8(8))); let v1 = loan_write(s1) { |r| f(r) }; assert(v1 == u8(8));
    let s2 = S::Three(In::Lo); let v2 = loan_write(s2) { |r| f(r) }; assert(v2 == u8(1));
    unit
}
