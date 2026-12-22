sum Mode { A, B }
fn tune(w: ref<write,u8>, m: Mode) -> u8 {
    let r = match m {
        A => { let o = replace(w, u8(1)); o },
        B => { u8(99) },
    };
    r
}
struct Box { v: u8, s: u8 }
fn main() -> unit {
    let x = Box { v: u8(7), s: u8(8) };
    let b = loan_write(x@v) { |w| tune(w, Mode::B) };
    assert(b == u8(99)); assert(x@v == u8(7));
    unit
}
