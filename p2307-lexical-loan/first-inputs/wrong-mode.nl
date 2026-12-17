fn main() -> unit {
    let cell = u8(7);
    loan_read(cell) { |slot| replace(slot, u8(9)); unit };
    unit
}
