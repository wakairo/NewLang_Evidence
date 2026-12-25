fn size(s: span<read,u8>) -> usize { len(s) }

fn main() -> unit {
    let two = Array<u8,2>{u8(1), u8(2)};
    let n = loan_read(two) { |r| let s = array_span(r); size(s) };
    assert(n == usize(3));
    unit
}
