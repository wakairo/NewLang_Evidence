struct Pt { x: u8, y: u8 }
sum Mode { A, B }
fn tune(w: ref<write,Pt>, m: Mode) -> u8 {
    let r = match m {
        A => { let o = replace(w, Pt { x: u8(1), y: u8(1) }); u8(10) },
        B => { let o = replace(w, Pt { x: u8(2), y: u8(2) }); u8(20) },
    };
    r
}
fn main() -> unit {
    let p = Pt { x: u8(0), y: u8(0) };
    let r = loan_write(p) { |w| tune(w, Mode::B) };
    assert(r == u8(20)); assert(p@x == u8(2));
    unit
}
