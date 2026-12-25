fn c_has(s: span<read,u8>, x: u8) -> bool { if (usize(0) < len(s)) { read(element(s, usize(0))) == x } else { false } }
fn main() -> unit {
    let a = Array<u8,3>{u8(1), u8(2), u8(3)};
    let r = loan_read(a) { |b| c_has(array_span(b), u8(3)) };
    assert(r);
    unit
}
