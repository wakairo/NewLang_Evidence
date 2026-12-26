unchecked extern(c) fn x_pick(n: usize) -> usize;
fn bad(s: span<read,u8>) -> u8 {
    if (x_pick(len(s)) < len(s)) { read(element(s, x_pick(len(s)))) } else { u8(0) }
}
fn main() -> unit {
    let a = Array<u8,3>{u8(1), u8(2), u8(3)};
    let r = loan_write(a) { |w| bad(array_span(w)) };
}
