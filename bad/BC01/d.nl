unchecked extern(c) fn x_clear(s: span<write,u8>) -> unit;
fn bad(top: u8) -> u8 {
    let a = Array<u8,2>{u8(5), u8(5)};
    loan_write(a) { |w|
        x_clear(array_span(w));
    };
    let d = loan_read(a) { |r| read(element(array_span(r), usize(0))) };
    top / d
}
fn main() -> unit {
    let r = bad(u8(100));
}
