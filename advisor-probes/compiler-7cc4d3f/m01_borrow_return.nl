sum Msg { Num(u8), Pair(u16), Empty, }
fn pick(m: ref<read,Msg>, lim: u8) -> u8 {
    match m {
        Num(p) => { let v = read(p); if (v < lim) { return v; } else { lim } },
        Pair(q) => { let w = read(q); if (w == u16(5)) { u8(5) } else { return u8(0); } },
        Empty => { return u8(9); },
    }
}
fn main() -> unit {
    let a = Msg::Num(u8(3)); let b = Msg::Pair(u16(5)); let c = Msg::Empty;
    let x = loan_read(a) { |r| pick(r, u8(10)) };
    let y = loan_read(b) { |r| pick(r, u8(10)) };
    let z = loan_read(c) { |r| pick(r, u8(10)) };
    assert(x == u8(3)); assert(y == u8(5)); assert(z == u8(9));
    unit
}
