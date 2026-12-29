fn main() -> unit {
    let x = u8(31);
    let p = loan_read(x) { |r| ptr_from_ref(r) };
    let addr = loan_write(p) { |w| ptr_from_ref(w) };
}
