fn main() -> unit {
    let x = u8(4);
    let before = loan_read(x) { |r| read(r) };
    let old = loan_write(x) { |w| replace(w, u8(9)) };
    let after = loan_read(x) { |r| read(r) };
    assert(before == u8(4));
    assert(old == u8(4));
    assert(after == u8(9));
    unit
}
