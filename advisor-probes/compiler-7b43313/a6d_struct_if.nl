struct Pt { x: u8, y: u8 }
fn tune(w: ref<write,Pt>, k: u8) -> u8 {
    let r = if (k < u8(10)) { let o = replace(w, Pt { x: u8(1), y: u8(1) }); u8(10) }
            else { let o = replace(w, Pt { x: u8(2), y: u8(2) }); u8(20) };
    r
}
fn main() -> unit {
    let p = Pt { x: u8(0), y: u8(0) };
    let r = loan_write(p) { |w| tune(w, u8(50)) };
    assert(r == u8(20)); assert(p@x == u8(2));
    unit
}
