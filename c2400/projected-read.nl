struct Reading { amount: u16, quality: u8 }
struct Frame { sample: Reading, marker: u8 }
fn capture(r: ref<read,Reading>) -> Reading { read(r) }
fn main() -> unit {
    let frame = Frame { sample: Reading { amount: u16(513), quality: u8(17) }, marker: u8(71) };
    let v = loan_read(frame) { |r| capture(r@sample) };
    assert(v@amount == u16(513));
    assert(v@quality == u8(17));
    assert(frame@marker == u8(71));
    unit
}
