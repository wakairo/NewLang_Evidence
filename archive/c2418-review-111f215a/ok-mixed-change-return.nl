sum Sig { Idle, Val(u8), Big(u8) }
fn step(r: ref<write,Sig>, go: bool) -> u8 {
    match r {
        Idle => { let o = replace(r, Sig::Val(u8(4))); return u8(1); },
        Val(p) => { let v = read(p); if (go) { let q = replace(p, u8(40)); return q; } else { unit }; v },
        Big(_) => { let o = replace(r, Sig::Idle); return u8(9); },
    }
}
fn code(s: Sig) -> u8 { match s { Idle => { u8(100) }, Val(p) => { p }, Big(p) => { u8(200) } } }
fn main() -> unit {
    let a = Sig::Idle;
    let x1 = loan_write(a) { |w| step(w, false) }; assert(x1 == u8(1)); let c1 = code(a); assert(c1 == u8(4));
    let x2 = loan_write(a) { |w| step(w, false) }; assert(x2 == u8(4)); let c2 = code(a); assert(c2 == u8(4));
    let x3 = loan_write(a) { |w| step(w, true) }; assert(x3 == u8(4)); let c3 = code(a); assert(c3 == u8(40));
    let b = Sig::Big(u8(9));
    let x4 = loan_write(b) { |w| step(w, true) }; assert(x4 == u8(9)); let c4 = code(b); assert(c4 == u8(100));
    unit
}
