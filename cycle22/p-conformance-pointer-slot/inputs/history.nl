fn main() -> unit {
    let x = u8(11);
    let y = u8(22);
    let z = u8(33);
    let p = loan_read(x) { |r| ptr_from_ref(r) };
    let q = loan_read(y) { |r| ptr_from_ref(r) };
    let last = loan_read(z) { |r| ptr_from_ref(r) };
    let first_copy = p;
    let a = loan_read_ptr(p) { |r| read(r) };
    let first_old = loan_write(p) { |slot| replace(slot, q) };
    let second_copy = loan_write(p) { |slot| read(slot) };
    let b = loan_read_ptr(p) { |r| read(r) };
    loan_write(p) { |slot| store(slot, last) };
    let c = loan_read_ptr(p) { |r| read(r) };
    let d = loan_read_ptr(first_copy) { |r| read(r) };
    let e = loan_read_ptr(first_old) { |r| read(r) };
    let f = loan_read_ptr(second_copy) { |r| read(r) };
    assert(a == u8(11));
    assert(b == u8(22));
    assert(c == u8(33));
    assert(d == u8(11));
    assert(e == u8(11));
    assert(f == u8(22));
}
