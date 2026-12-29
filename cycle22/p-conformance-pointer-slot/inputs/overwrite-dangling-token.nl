fn main() -> unit {
    let y = u8(22);
    let p = { let x = u8(11); loan_read(x) { |r| ptr_from_ref(r) } };
    let q = loan_read(y) { |r| ptr_from_ref(r) };
    loan_write(p) { |slot| store(slot, q) };
    let current = loan_read_ptr(p) { |r| read(r) };
    assert(current == u8(22));
}
