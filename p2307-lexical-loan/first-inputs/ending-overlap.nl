fn main() -> unit {
    let cell = u8(7);
    loan_write(cell) { |slot| end_local(cell); read(slot); unit };
    unit
}
