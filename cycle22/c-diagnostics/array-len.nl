fn main() -> unit {
    let x = Array<u8,2>{u8(1), u8(2)};
    let n = loan_read(x) { |r| len(array_span(r)) };
    assert(n == usize(2));
}
