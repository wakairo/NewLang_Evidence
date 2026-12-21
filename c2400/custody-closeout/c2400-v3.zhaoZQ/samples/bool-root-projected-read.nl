struct Cell { flag: bool, marker: u8 }
fn capture(r: ref<read,Cell>, marker: u8) -> Cell {
    Cell { flag: read(r@flag), marker: marker }
}
fn main() -> unit {
    let cell = Cell { flag: true, marker: u8(17) };
    let result = loan_read(cell) { |r| capture(r, u8(29)) };
    assert(result@flag);
    assert(result@marker == u8(29));
    assert(cell@marker == u8(17));
    unit
}
