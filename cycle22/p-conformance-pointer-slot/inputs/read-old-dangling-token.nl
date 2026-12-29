fn main() -> unit {
    let y = u8(22);
    let p = { let x = u8(11); loan_read(x) { |r| ptr_from_ref(r) } };
    let q = loan_read(y) { |r| ptr_from_ref(r) };
    let old = loan_write(p) { |slot| replace(slot, q) };
    loan_read_ptr(old) { |r| unit };
}
