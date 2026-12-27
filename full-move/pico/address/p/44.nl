// 44 heap: a place found in the first input is used in the second one of the same length, at run time
fn find(s: span<read,u8>, x: u8) -> usize {
    loop (i = usize(0)) { if (i < len(s)) { if (read(element(s, i)) == x) { return i; } else { continue(i + usize(1)); } } else { return i; } }
}
fn at_or(s: span<read,u8>, at: usize) -> u8 { if (at < len(s)) { read(element(s, at)) } else { u8(0) } }
fn main() -> unit {
    let a = Array<u8,4>{u8(65),u8(58),u8(66),u8(67)};
    let b = Array<u8,4>{u8(58),u8(68),u8(69),u8(70)};
    let at = loan_read(a) { |r| find(array_span(r), u8(58)) };
    let c = loan_read(b) { |r| at_or(array_span(r), at) };
    assert(c == u8(58));
}
