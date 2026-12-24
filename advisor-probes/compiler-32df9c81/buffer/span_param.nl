fn first(s: span<read,u8>) -> u8 {
    if (usize(0) < len(s)) { read(element(s, usize(0))) } else { u8(0) }
}
fn main() -> unit {
    let a = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)};
    let x = loan_read(a) { |r| first(array_span(r)) };
    assert(x == u8(1));
    unit
}
