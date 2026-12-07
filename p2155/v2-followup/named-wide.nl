struct Measure<N> { marker: u8, amount: N }
fn main() -> unit {
    let input = usize(300);
    let packet = Measure<usize>{amount: input, marker: u8(19)};
    let Measure<usize>{marker, amount} = packet;
    let saved_marker = marker;
    let saved_amount = amount;
    unit
}
