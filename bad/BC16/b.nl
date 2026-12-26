unchecked extern(c) fn x_clear(s: span<write,u8>) -> unit;
fn bad(s: span<write,u8>) -> u8 {
    let r = x_clear(s);
    r
}
fn main() -> unit {
    let a = Array<u8,3>{u8(1), u8(2), u8(3)};
    let r = loan_write(a) { |w| bad(array_span(w)) };
}
