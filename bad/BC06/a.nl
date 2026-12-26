unchecked extern(c) fn x_read(s: span<write,u8>) -> usize;
unchecked extern(c) fn x_put(s: span<read,u8>) -> unit;
fn bad(s: span<write,u8>) -> unit {
    let n = x_read(s);
    x_put(subspan(s, usize(0), n))
}
fn main() -> unit {
    let a = Array<u8,3>{u8(1), u8(2), u8(3)};
    let r = loan_write(a) { |w| bad(array_span(w)) };
}
