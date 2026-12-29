fn choose(change: bool) -> u8 {
    let x = u8(31);
    let y = u8(59);
    let p = loan_read(x) { |r| ptr_from_ref(r) };
    let q = loan_read(y) { |r| ptr_from_ref(r) };
    if (change) {
        let local = p;
        loan_write(local) { |w| store(w, q) };
        loan_read_ptr(local) { |r| read(r) }
    } else {
        loan_read_ptr(p) { |r| read(r) }
    }
}
fn main() -> unit {
    let a = choose(true);
    let b = choose(false);
    assert(a == u8(59));
    assert(b == u8(31));
}
