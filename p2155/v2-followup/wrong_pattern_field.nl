struct Measure<N> { marker: u8, amount: N }
fn main() -> unit {
    let packet = Measure<usize>{amount: usize(300), marker: u8(19)};
    let Measure<usize>{marker, missing} = packet;
    let saved_marker = marker;
    let saved_amount = missing;
    unit
}
