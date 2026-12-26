struct S { a: u8, b: u8 }
fn go() -> unit {
    let o = S { a: u8(1), b: u8(2) };
    let r = loop (p = usize(0)) {
        if (p < usize(4)) {
            let v = if (p < usize(2)) { u8(6) } else { u8(9) };
            let old = loan_write(o@b) { |w| replace(w, v) };
            continue(p + usize(1));
        } else { break p; }
    };
    unit
}
fn main() -> unit { go() }
