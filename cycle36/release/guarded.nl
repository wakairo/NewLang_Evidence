fn f(b: bool, c: u8) -> u8 {
    if (b) {
        loop (i = u8(0)) {
            if (i < u8(2)) { continue(i + u8(1)); }
            else { if (c == u8(3)) { return u8(9); } else { unit }; break unit; }
        };
        unit
    } else { unit };
    u8(2)
}
fn go(b: bool, c: u8) -> u8 {
    let v = f(b, c);
    let a = Array<u8, 4> { u8(0), u8(1), u8(2), u8(3) };
    loan_read(a) { |s| if (v < u8(4)) { read(element(array_span(s), usize(v))) } else { u8(0) } }
}
fn main() -> unit { let x = go(true, u8(3)); unit }
