fn step(s: span<read,u8>, i: usize) -> u8 { read(element(s, i)) }
fn main() -> unit {
    let t = Array<u8,3>{u8(97), u8(98), u8(99)};
    let r = loan_read(t) { |p| step(array_span(p), usize(1)) };
    assert(r == u8(98));
    unit
}
