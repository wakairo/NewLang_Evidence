fn main() -> unit {
    let x = u8(11);
    let p = loan_read(x) { |r| ptr_from_ref(r) };
    loan_write(p) { |slot| let pointer = read(slot); store(pointer, u8(9)); };
}
