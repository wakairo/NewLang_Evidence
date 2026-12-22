sum Mode { A, B, C, D, E }
fn tune(w: ref<write,u16>, m: Mode) -> u16 {
    let r = match m {
        A => { let o = replace(w, u16(1)); o },
        B => { return u16(900); },
        C => { let o = replace(w, u16(3)); u16(30) },
        D => { return u16(901); },
        E => { let o = replace(w, u16(5)); u16(50) },
    };
    r
}
struct Box { v: u16, s: u16 }
fn main() -> unit {
    let x = Box { v: u16(7), s: u16(8) };
    let a = loan_write(x@v) { |w| tune(w, Mode::A) };
    assert(a == u16(7)); assert(x@v == u16(1));
    let b = loan_write(x@v) { |w| tune(w, Mode::B) };
    assert(b == u16(900)); assert(x@v == u16(1));
    let e = loan_write(x@v) { |w| tune(w, Mode::E) };
    assert(e == u16(50)); assert(x@v == u16(5)); assert(x@s == u16(8));
    unit
}
