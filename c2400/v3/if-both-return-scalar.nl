struct Cell { value: u8, marker: u8 }
fn step(w: ref<write,Cell>, first: bool) -> u8 {
    if (first) {
        return read(w@value);
    } else {
        let old = replace(w@value, u8(53));
        assert(old == u8(29));
        return read(w@value);
    }
}
fn main() -> unit {
    let a = Cell { value: u8(29), marker: u8(83) };
    let b = Cell { value: u8(29), marker: u8(97) };
    let early = loan_write(a) { |w| step(w, true) };
    let late = loan_write(b) { |w| step(w, false) };
    assert(early == u8(29));
    assert(a@value == u8(29));
    assert(late == u8(53));
    assert(b@value == u8(53));
    assert(a@marker == u8(83));
    assert(b@marker == u8(97));
    unit
}
