sum S { None0, One(u8), Two(u16) }
fn g(r: ref<read,S>) -> u8 { match r { None0 => { u8(0) }, One(p) => { read(p) }, Two(p) => { u8(2) }, } }
fn f(r: ref<write,S>, k: u8) -> u8 {
    match r {
        None0 => { return u8(9); },
        One(p) => { let v = replace(p, k); if (v == u8(5)) { return u8(55); } else { unit }; u8(1) },
        Two(p) => { if (k == u8(3)) { store(p, u16(7)); return u8(3); } else { return u8(4); } },
    }
}
fn swapit(r: ref<write,S>, k: bool) -> u8 { if (k) { return u8(1); } else { unit }; let o = replace(r, S::One(u8(77))); g2(o) }
fn g2(s: S) -> u8 { match s { None0 => { u8(0) }, One(v) => { v }, Two(v) => { u8(2) }, } }

fn main() -> unit {
    let s = S::One(u8(5)); let other = S::One(u8(33));
    let a = loan_write(s) { |r| f(r, u8(6)) }; assert(a == u8(55));
    let b = loan_read(s) { |r| g(r) }; assert(b == u8(6));
    let c = loan_write(s) { |r| f(r, u8(7)) }; assert(c == u8(1));
    let d = loan_read(s) { |r| g(r) }; assert(d == u8(7));
    let e = loan_write(s) { |r| swapit(r, false) }; assert(e == u8(7));
    let h = loan_read(s) { |r| g(r) }; assert(h == u8(77));




    let m = loan_read(other) { |r| g(r) }; assert(m == u8(33));
    let t = S::Two(u16(9));
    let n = loan_write(t) { |r| f(r, u8(3)) }; assert(n == u8(3));
    let o = loan_write(t) { |r| f(r, u8(2)) }; assert(o == u8(4));
    unit
}
