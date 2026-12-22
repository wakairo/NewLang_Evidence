sum Mode { A, B, C }
sum Sub { X, Y }
fn tune(w: ref<write,u8>, m: Mode, s: Sub) -> u8 {
    let r = match m {
        A => { let o = replace(w, u8(1)); o },
        B => {
            let inner = match s {
                X => { let o = replace(w, u8(2)); u8(20) },
                Y => { let o = replace(w, u8(3)); u8(30) },
            };
            inner
        },
        C => { let o = replace(w, u8(4)); u8(40) },
    };
    r
}
struct Box { v: u8, s: u8 }
fn main() -> unit {
    let x = Box { v: u8(7), s: u8(8) };
    let b = loan_write(x@v) { |w| tune(w, Mode::B, Sub::Y) };
    assert(b == u8(30)); assert(x@v == u8(3)); assert(x@s == u8(8));
    unit
}
