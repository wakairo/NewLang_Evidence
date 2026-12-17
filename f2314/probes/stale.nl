fn main() -> unit {
    let cell = usize(4);
    assert(cell != usize(0));
    loan_write(cell) { |w| let alias = w; store(alias, usize(0)); unit };
    let invalid = usize(95) / cell;
    invalid;
    unit
}
