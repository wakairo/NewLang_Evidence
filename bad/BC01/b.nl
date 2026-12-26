unchecked extern(c) fn x_clear(s: span<write,u8>) -> unit;
fn mid(s: span<write,u8>) -> unit { x_clear(s) }
fn bad(top: u8) -> u8 {
    let a = Array<u8,2>{u8(5), u8(5)};
    loan_write(a) { |w|
        let s = array_span(w);
        store(element(s, usize(0)), u8(5));
        mid(s);
        top / read(element(s, usize(0)))
    }
}
fn main() -> unit {
    let r = bad(u8(100));
}
