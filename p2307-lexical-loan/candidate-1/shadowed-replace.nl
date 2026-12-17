fn main() -> unit {
    let cell = usize(7);
    let replace = usize(6);
    let old = loan_write(cell) { |w| replace(w, usize(9)) };
    old;
    unit
}
