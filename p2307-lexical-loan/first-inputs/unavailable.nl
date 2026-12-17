fn main() -> unit {
    { let cell = usize(7); unit };
    loan_write(cell) { |slot| replace(slot, usize(9)); unit };
    unit
}
