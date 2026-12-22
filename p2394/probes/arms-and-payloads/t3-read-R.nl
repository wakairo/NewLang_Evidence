struct Pair { a: u8, b: u8 }
sum In { Lo, Hi(u8) }
sum S { None0, One(u8), Two(Pair), Three(In), Four(usize) }
fn h1(p: ref<read,u8>) -> u8 { read(p) }
fn h2(p: ref<read,Pair>) -> u8 { let x = p@a; let y = p@b; let xx = read(x); u8(13) }
fn h3(p: ref<read,In>) -> u8 { match p { Lo => { u8(1) }, Hi(q) => { read(q) }, } }
fn h4(p: ref<read,usize>) -> u8 { let n = read(p); if (n == usize(9)) { u8(9) } else { u8(1) } }
fn f(r: ref<read,S>) -> u8 { match r { None0 => { u8(0) }, One(p) => { h1(p) }, Two(p) => { h2(p) }, Three(p) => { h3(p) }, Four(p) => { h4(p) }, } }
fn main() -> unit {
    let s0 = S::None0; let v0 = loan_read(s0) { |r| f(r) }; assert(v0 == u8(0));
    let s1 = S::One(u8(5)); let v1 = loan_read(s1) { |r| f(r) }; assert(v1 == u8(5));
    let s2 = S::Two(Pair { a: u8(6), b: u8(7) }); let v2 = loan_read(s2) { |r| f(r) }; assert(v2 == u8(13));
    let s3 = S::Three(In::Hi(u8(8))); let v3 = loan_read(s3) { |r| f(r) }; assert(v3 == u8(8));
    let s4 = S::Four(usize(9)); let v4 = loan_read(s4) { |r| f(r) }; assert(v4 == u8(9));
    unit
}
