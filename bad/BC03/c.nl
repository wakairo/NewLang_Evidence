unchecked extern(c) fn x_pick(n: usize) -> usize;
fn choose(n: usize) -> usize { x_pick(n) }
fn bad(s: span<read,u8>) -> u8 {
    let i = choose(len(s));
    return read(element(s, i));
}
fn main() -> unit {
    let a = Array<u8,3>{u8(1), u8(2), u8(3)};
    let r = loan_write(a) { |w| bad(array_span(w)) };
}
