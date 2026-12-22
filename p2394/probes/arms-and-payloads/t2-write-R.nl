struct Pair { a: u8, b: u8 }
sum In { Lo, Hi(u8) }
sum S { None0, One(u8), Two(Pair), Three(In), Four(usize) }
fn f(w: ref<write,u8>, r: ref<read,S>) -> u8 { let z = match r { None0 => { return u8(9); }, One(p) => { let v = read(p); let o = replace(w, v); o }, Two(p) => { let o = replace(w, u8(2)); o }, Three(p) => { let o = replace(w, u8(3)); return u8(3); }, Four(p) => { let o = replace(w, u8(4)); o }, }; z }
fn g(w: ref<write,u8>, s: S) -> u8 { loan_read(s) { |r| f(w, r) } }
fn main() -> unit { let c0 = u8(100); let s0 = S::None0; let v0 = loan_write(c0) { |w| g(w, s0) }; assert(v0 == u8(9)); assert(c0 == u8(100)); let c1 = u8(100); let s1 = S::One(u8(5)); let v1 = loan_write(c1) { |w| g(w, s1) }; assert(v1 == u8(100)); assert(c1 == u8(5)); let c2 = u8(100); let s2 = S::Three(In::Lo); let v2 = loan_write(c2) { |w| g(w, s2) }; assert(v2 == u8(3)); assert(c2 == u8(3)); let c3 = u8(100); let s3 = S::Four(usize(1)); let v3 = loan_write(c3) { |w| g(w, s3) }; assert(v3 == u8(100)); assert(c3 == u8(4)); unit }
