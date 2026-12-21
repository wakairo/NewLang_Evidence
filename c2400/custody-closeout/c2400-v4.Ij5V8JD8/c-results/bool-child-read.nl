struct Cell { flag: bool, marker: u8 }
fn capture(r: ref<read,bool>, marker: u8) -> Cell {
    Cell { flag: read(r), marker: marker }
}
fn main() -> unit {
    let cell = Cell { flag: true, marker: u8(17) };
    let result = loan_read(cell@flag) { |r| capture(r, u8(29)) };
    assert(result@flag);
    assert(result@marker == u8(29));
    assert(cell@marker == u8(17));
    unit
}
