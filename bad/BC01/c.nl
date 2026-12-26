unchecked extern(c) fn x_clear(s: span<write,u8>) -> unit;
fn bad(top: u8) -> u8 {
    let a = Array<u8,2>{u8(5), u8(5)};
    loan_write(a) { |w|
        let s = array_span(w);
        let t = subspan(s, usize(0), usize(1));
        store(element(s, usize(0)), u8(5));
        x_clear(t);
        top / read(element(s, usize(0)))
    }
}
fn main() -> unit {
    let r = bad(u8(100));
}
