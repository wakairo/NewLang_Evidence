fn at_or(s: span<read,u8>, i: usize, miss: u8) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { miss }
}
fn best(a: u8, b: u8) -> u8 { if (a < b) { b } else { a } }
fn best_two(s: span<read,u8>, i: usize) -> u8 {
    if (i < usize(100)) { best(at_or(s, i, u8(0)), at_or(s, i + usize(1), u8(0))) } else { u8(0) }
}
fn best_four(s: span<read,u8>, i: usize) -> u8 {
    if (i < usize(100)) { best(best_two(s, i), best_two(s, i + usize(2))) } else { u8(0) }
}
fn best_eight(s: span<read,u8>) -> u8 { best(best_four(s, usize(0)), best_four(s, usize(4))) }
fn tail_best(s: span<read,u8>, from: usize) -> u8 {
    if (from <= len(s)) { best_eight(subspan(s, from, len(s) - from)) } else { u8(255) }
}
fn main() -> unit {
    let a = Array<u8,6>{u8(3), u8(70), u8(8), u8(41), u8(5), u8(6)};
    let x = loan_read(a) { |r| tail_best(array_span(r), usize(0)) };
    assert(x == u8(70));
    let y = loan_read(a) { |r| tail_best(array_span(r), usize(2)) };
    assert(y == u8(41));
    let z = loan_read(a) { |r| tail_best(array_span(r), usize(6)) };
    assert(z == u8(0));
    let w = loan_read(a) { |r| tail_best(array_span(r), usize(7)) };
    assert(w == u8(255));
}
