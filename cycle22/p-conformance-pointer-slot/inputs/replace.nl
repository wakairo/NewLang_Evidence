fn main() -> unit {
    let left = u8(11);
    let right = u8(22);
    let p = loan_read(left) { |r| ptr_from_ref(r) };
    let q = loan_read(right) { |r| ptr_from_ref(r) };
    let old = loan_write(p) { |slot| replace(slot, q) };
    let former = loan_read_ptr(old) { |r| read(r) };
    let current = loan_read_ptr(p) { |r| read(r) };
    assert(former == u8(11));
    assert(current == u8(22));
}
