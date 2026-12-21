struct Cell { value: u8, marker: u8 }
fn step(w: ref<write,u8>, first: bool, incoming: u8) -> u8 {
    if (first) {
        return replace(w, incoming);
    } else {
        return read(w);
    }
}
fn main() -> unit {
    let a = Cell { value: u8(29), marker: u8(83) };
    let b = Cell { value: u8(31), marker: u8(97) };
    let swapped = loan_write(a@value) { |w| step(w, true, u8(53)) };
    let observed = loan_write(b@value) { |w| step(w, false, u8(53)) };
    assert(swapped == u8(29));
    assert(a@value == u8(53));
    assert(observed == u8(31));
    assert(b@value == u8(31));
    assert(a@marker == u8(83));
    assert(b@marker == u8(97));
    unit
}
