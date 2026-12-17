fn main() -> unit {
    let cell = usize(7);
    loan_write(cell) { |slot| replace(slot, u8(9)); unit };
    unit
}
