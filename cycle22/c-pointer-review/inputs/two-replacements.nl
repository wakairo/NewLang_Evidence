fn main() -> unit {
    let left = u8(11);
    let right = u8(22);
    let p = loan_read(left) { |r| ptr_from_ref(r) };
    let q = loan_read(right) { |r| ptr_from_ref(r) };
    let saved = p;
    let old_first = loan_write(p) { |w| replace(w, q) };
    let during = loan_read_ptr(p) { |r| read(r) };
    let old_second = loan_write(p) { |w| replace(w, saved) };
    let after = loan_read_ptr(p) { |r| read(r) };
    let first = loan_read_ptr(old_first) { |r| read(r) };
    let second = loan_read_ptr(old_second) { |r| read(r) };
    let untouched = loan_read_ptr(q) { |r| read(r) };
    assert(during == u8(22));
    assert(after == u8(11));
    assert(first == u8(11));
    assert(second == u8(22));
    assert(untouched == u8(22));
}
