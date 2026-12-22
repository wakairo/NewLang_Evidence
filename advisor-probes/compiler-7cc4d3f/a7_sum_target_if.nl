sum Mode { A, B }
fn tune(w: ref<write,Mode>, k: u8) -> u8 {
    let r = if (k < u8(10)) { let o = replace(w, Mode::A); u8(10) }
            else { let o = replace(w, Mode::B); u8(20) };
    r
}
fn main() -> unit {
    let m = Mode::A;
    let r = loan_write(m) { |w| tune(w, u8(50)) };
    assert(r == u8(20));
    unit
}
