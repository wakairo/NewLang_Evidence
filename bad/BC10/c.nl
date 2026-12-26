unchecked extern(c) fn x_clear(s: span<write,u8>) -> unit;
fn bad(v: u16) -> unit {
    let a = Array<u16,2>{v, v};
    loan_write(a) { |w| x_clear(array_span(w)) }
}
fn main() -> unit {
    let r = bad(u16(1));
}
