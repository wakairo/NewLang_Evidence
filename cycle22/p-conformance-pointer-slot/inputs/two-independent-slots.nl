fn main() -> unit {
    let x = u8(11);
    let y = u8(22);
    let z = u8(33);
    let p = loan_read(x) { |r| ptr_from_ref(r) };
    let q = loan_read(y) { |r| ptr_from_ref(r) };
    let last = loan_read(z) { |r| ptr_from_ref(r) };
    let old_p = loan_write(p) { |slot| replace(slot, q) };
    let old_q = loan_write(q) { |slot| replace(slot, last) };
    let a = loan_read_ptr(old_p) { |r| read(r) };
    let b = loan_read_ptr(old_q) { |r| read(r) };
    let c = loan_read_ptr(p) { |r| read(r) };
    let d = loan_read_ptr(q) { |r| read(r) };
    assert(a == u8(11));
    assert(b == u8(22));
    assert(c == u8(22));
    assert(d == u8(33));
}
