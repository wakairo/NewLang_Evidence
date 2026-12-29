fn main() -> unit {
    let left = u8(11);
    let right = u8(22);
    let p = loan_read(left) { |r| ptr_from_ref(r) };
    let q = loan_read(right) { |r| ptr_from_ref(r) };
    let observed = loan_write(p) { |slot|
        let result = loan_read_ptr(p) { |r| read(r) };
        store(slot, q);
        result
    };
    assert(observed == u8(11));
}
