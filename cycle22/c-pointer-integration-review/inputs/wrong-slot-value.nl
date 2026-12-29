fn main() -> unit {
    let left = u8(11);
    let p = loan_read(left) { |r| ptr_from_ref(r) };
    let done = loan_write(p) { |w| store(w, u8(22)) };
}
