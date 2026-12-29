fn read_at(s: span<read,u8>, i: usize) -> u8 {
    read(element(s, i))
}

fn main() -> unit {
    let bytes = Array<u8,1>{u8(61)};
    let value = loan_read(bytes) { |r| read_at(array_span(r), usize(0)) };
    assert(value == u8(61));
}
