struct Pair { a: u8, b: u8 }
sum In { Lo, Hi(u8) }
sum S { None0, One(u8), Two(Pair), Three(In), Four(usize) }
fn h(p: ref<write,u8>) -> u8 { let x = read(p); if (x == u8(5)) { replace(p, u8(51)) } else { u8(0) } }
fn f(r: ref<write,S>) -> u8 { match r { None0 => { u8(0) }, One(p) => { h(p) }, Two(p) => { u8(1) }, Three(p) => { u8(1) }, Four(p) => { u8(1) }, } }
fn main() -> unit {
    let s0 = S::None0; let v0 = loan_write(s0) { |r| f(r) }; assert(v0 == u8(0));
    let s1 = S::One(u8(5)); let v1 = loan_write(s1) { |r| f(r) }; assert(v1 == u8(5));
    unit
}
