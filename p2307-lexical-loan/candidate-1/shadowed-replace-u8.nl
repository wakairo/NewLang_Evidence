fn main() -> unit {
    let cell = u8(7);
    let replace = u8(6);
    let old = loan_write(cell) { |w| replace(w, u8(9)) };
    old;
    unit
}
