fn is3(v: span<read,u8>, a: u8, b: u8, c: u8) -> bool {
    if (len(v) == usize(3)) {
        if (read(element(v, usize(0))) == a) {
            if (read(element(v, usize(1))) == b) { read(element(v, usize(2))) == c } else { false }
        } else { false }
    } else { false }
}
fn is5(v: span<read,u8>, a: u8, b: u8, c: u8, d: u8, e: u8) -> bool {
    if (len(v) == usize(5)) {
        if (read(element(v, usize(0))) == a) {
            if (read(element(v, usize(1))) == b) {
                if (read(element(v, usize(2))) == c) {
                    if (read(element(v, usize(3))) == d) { read(element(v, usize(4))) == e } else { false }
                } else { false }
            } else { false }
        } else { false }
    } else { false }
}
fn word(v: span<read,u8>) -> u8 {
    if (is5(v, u8(110), u8(101), u8(118), u8(101), u8(114))) { return u8(1); } else { unit };
    if (is5(v, u8(102), u8(97), u8(108), u8(115), u8(101))) { return u8(1); } else { unit };
    if (is3(v, u8(97), u8(108), u8(108))) { return u8(2); } else { unit };
    if (is3(v, u8(110), u8(111), u8(119))) { u8(2) } else { u8(0) }
}
fn value_kind(value: Option<span<read,u8>>) -> u8 {
    match value { None => { u8(3) }, Some(v) => { word(v) }, }
}
fn main() -> unit {
    let a = Array<u8,3>{u8(97), u8(108), u8(108)};
    let r = loan_read(a) { |x| value_kind(Option<span<read,u8>>::Some(array_span(x))) };
    unit
}
