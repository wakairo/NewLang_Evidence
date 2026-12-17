fn choose(observed: u8) -> usize {
    let cell = usize(2);
    let marker = if (observed == u8(7)) {
        loan_write(cell) { |w| store(w, usize(11)); unit };
        usize(5)
    } else {
        loop () { continue(); }
    };
    let current = loan_read(cell) { |r| read(r) };
    assert(marker == usize(5));
    current
}
fn main() -> unit {
    let value = choose(u8(7));
    assert(value == usize(11));
    unit
}
