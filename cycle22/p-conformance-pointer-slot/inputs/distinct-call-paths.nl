fn step(change: bool) -> u8 {
    let left = u8(31);
    let right = u8(59);
    let p = loan_read(left) { |r| ptr_from_ref(r) };
    let q = loan_read(right) { |r| ptr_from_ref(r) };
    if (change) {
        let done = loan_write(p) { |w| store(w, q) };
        loan_read_ptr(p) { |r| read(r) }
    } else {
        loan_read_ptr(p) { |r| read(r) }
    }
}

fn main() -> unit {
    let changed = step(true);
    let unchanged = step(false);
    assert(changed == u8(59));
    assert(unchanged == u8(31));
}
