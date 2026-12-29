fn main() -> unit {
    let x = u8(11);
    let y = u8(22);
    let p = loan_read(x) { |r| ptr_from_ref(r) };
    let q = loan_read(y) { |r| ptr_from_ref(r) };
    let original = loan_read_ptr(p) { |r| read(r) };
    let second = loan_read_ptr(q) { |r| read(r) };
    assert(original == u8(11));
    assert(second == u8(22));
}
