fn main() -> unit {
    let x = usize(4);
    let before = loan_read(x) { |r| read(r) };
    let old = loan_write(x) { |w| replace(w, usize(9)) };
    let after = loan_read(x) { |r| read(r) };
    assert(before == usize(4));
    assert(old == usize(4));
    assert(after == usize(9));
    unit
}
