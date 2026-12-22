sum Sig { Idle, Val(u8), Big(u8) }
fn twice(r: ref<read,Sig>) -> u8 {
    match r { Idle => { return u8(1); }, Val(p) => { unit }, Big(p) => { unit }, };
    match r { Idle => { u8(77) }, Val(p) => { read(p) }, Big(p) => { u8(50) }, }
}
fn main() -> unit {
    let a = Sig::Idle; let b = Sig::Val(u8(6)); let c = Sig::Big(u8(7));
    let x = loan_read(a) { |r| twice(r) }; assert(x == u8(1));
    let y = loan_read(b) { |r| twice(r) }; assert(y == u8(6));
    let z = loan_read(c) { |r| twice(r) }; assert(z == u8(50));
    unit
}
