struct Cell { value: u8, marker: u8 }
sum Phase { Early, Late }
fn step(w: ref<write,Cell>, phase: Phase) -> Cell {
    match phase {
        Early => { return read(w); },
        Late => { unit },
    };
    let old = replace(w@value, u8(53));
    assert(old == u8(29));
    read(w)
}
fn main() -> unit {
    let a = Cell { value: u8(29), marker: u8(83) };
    let b = Cell { value: u8(29), marker: u8(97) };
    let early = loan_write(a) { |w| step(w, Phase::Early) };
    let late = loan_write(b) { |w| step(w, Phase::Late) };
    assert(early@value == u8(29));
    assert(a@value == u8(29));
    assert(late@value == u8(53));
    assert(b@value == u8(53));
    assert(a@marker == u8(83));
    assert(b@marker == u8(97));
    unit
}
