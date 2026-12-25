fn decode(s: span<read,u8>) -> usize {
    if (len(s) == usize(0)) { return usize(0); } else { unit };
    if (read(element(s, usize(0))) < u8(128)) { usize(1) } else { len(s) }
}
fn step(s: span<read,u8>, at: usize, mb_max: usize) -> usize {
    if (at >= len(s)) { return usize(0); } else { unit };
    decode(subspan(s, at, len(s) - at))
}
fn main() -> unit {
    let a = Array<u8,2>{u8(97), u8(98)};
    let r = loan_read(a) { |x| step(array_span(x), usize(1), usize(6)) };
    unit
}
