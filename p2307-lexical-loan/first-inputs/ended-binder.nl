fn main() -> unit {
    let cell = usize(7);
    loan_write(cell) { |slot| replace(slot, usize(9)); unit };
    replace(slot, usize(10));
    unit
}
