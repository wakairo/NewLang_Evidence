fn main() -> unit {
    let x = u8(31);
    let y = u8(59);
    let p = loan_read(x) { |r| ptr_from_ref(r) };
    let q = loan_read(y) { |r| ptr_from_ref(r) };
    if (false) {
        loan_write(p) { |w| store(w, q) }
    } else { unit };
    let b = loan_read_ptr(p) { |r| read(r) };
    assert(b == u8(31));
}
